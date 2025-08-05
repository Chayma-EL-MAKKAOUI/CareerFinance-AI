import json
import os
from typing import List, Dict, Any, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from dataclasses import dataclass
import pickle
from pathlib import Path

@dataclass
class LinkedInProfile:
    """Structure pour représenter un profil LinkedIn"""
    name: str
    title: str
    company: str
    location: str
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    skills: List[str]
    summary: str
    connections: int
    raw_data: Dict[str, Any]

class LinkedInRAGService:
    """Service RAG pour les données LinkedIn"""
    
    def __init__(self, data_path: str = "data/linkedin_scraped_fixed.json"):
        self.data_path = data_path
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Modèle léger pour les embeddings
        self.profiles: List[LinkedInProfile] = []
        self.embeddings: Optional[np.ndarray] = None
        self.index: Optional[faiss.Index] = None
        self.index_path = "data/linkedin_index.faiss"
        self.embeddings_path = "data/linkedin_embeddings.pkl"
        
    def load_linkedin_data(self) -> List[LinkedInProfile]:
        """Charge et parse les données LinkedIn depuis le fichier JSON"""
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Fichier LinkedIn non trouvé: {self.data_path}")
            
        with open(self.data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        profiles = []
        
        # Adapter selon la structure réelle du JSON
        if isinstance(data, list):
            for item in data:
                profile = self._parse_profile(item)
                if profile:
                    profiles.append(profile)
        elif isinstance(data, dict):
            # Si c'est un dictionnaire avec des profils
            for key, item in data.items():
                profile = self._parse_profile(item)
                if profile:
                    profiles.append(profile)
        
        self.profiles = profiles
        return profiles
    
    def _parse_profile(self, data: Dict[str, Any]) -> Optional[LinkedInProfile]:
        """Parse un profil individuel depuis les données JSON LinkedIn"""
        try:
            # Adapter selon la structure réelle du JSON LinkedIn
            name = data.get('nom', data.get('name', 'Unknown'))
            title = data.get('titre', data.get('title', ''))

            # Extraire l'entreprise actuelle depuis l'expérience
            experience_list = data.get('experience', [])
            current_company = ''
            location = ''

            if experience_list and len(experience_list) > 0:
                # Prendre la première expérience (la plus récente)
                latest_exp = experience_list[0]
                if isinstance(latest_exp, dict):
                    current_company = latest_exp.get('entreprise', '').split('·')[0].strip()
                    location = latest_exp.get('localisation', '')

            # Formation - convertir le texte en liste structurée
            formation_text = data.get('formation', '')
            education = []
            if formation_text:
                # Essayer de parser la formation (format complexe dans votre JSON)
                education = [{'description': formation_text}]

            # Compétences
            skills = data.get('competences', [])
            if not isinstance(skills, list):
                skills = []

            # Créer un résumé à partir des données disponibles
            summary_parts = []
            if title:
                summary_parts.append(f"Titre: {title}")
            if current_company:
                summary_parts.append(f"Entreprise: {current_company}")
            if location:
                summary_parts.append(f"Localisation: {location}")

            # Ajouter l'expérience récente
            if experience_list:
                summary_parts.append(f"Expériences: {len(experience_list)} postes")
                for exp in experience_list[:2]:  # Prendre les 2 plus récentes
                    if isinstance(exp, dict):
                        poste = exp.get('poste', '')
                        entreprise = exp.get('entreprise', '')
                        if poste:
                            summary_parts.append(f"- {poste} chez {entreprise}")

            summary = '. '.join(summary_parts)

            return LinkedInProfile(
                name=name,
                title=title,
                company=current_company,
                location=location,
                experience=experience_list,
                education=education,
                skills=skills,
                summary=summary,
                connections=0,  # Pas d'info sur les connexions dans ce JSON
                raw_data=data
            )
        except Exception as e:
            print(f"Erreur lors du parsing du profil {data.get('nom', 'Unknown')}: {e}")
            return None
    
    def create_embeddings(self) -> np.ndarray:
        """Crée les embeddings pour tous les profils"""
        if not self.profiles:
            self.load_linkedin_data()
        
        # Créer des textes représentatifs pour chaque profil
        texts = []
        for profile in self.profiles:
            # Combiner les informations importantes du profil
            text_parts = [
                profile.name,
                profile.title,
                profile.company,
                profile.location,
                profile.summary,
                ' '.join(profile.skills),
            ]
            
            # Ajouter l'expérience (structure LinkedIn spécifique)
            for exp in profile.experience:
                if isinstance(exp, dict):
                    text_parts.extend([
                        exp.get('poste', ''),
                        exp.get('entreprise', ''),
                        exp.get('localisation', ''),
                        exp.get('periode', ''),
                        exp.get('description', '') or ''
                    ])
                elif isinstance(exp, str):
                    text_parts.append(exp)

            # Ajouter l'éducation (format texte dans ce JSON)
            for edu in profile.education:
                if isinstance(edu, dict):
                    text_parts.append(edu.get('description', ''))
                elif isinstance(edu, str):
                    text_parts.append(edu)
            
            # Joindre et nettoyer le texte
            full_text = ' '.join(filter(None, text_parts))
            texts.append(full_text)
        
        # Générer les embeddings
        print(f"Génération des embeddings pour {len(texts)} profils...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        self.embeddings = embeddings
        
        return embeddings
    
    def build_index(self) -> faiss.Index:
        """Construit l'index FAISS pour la recherche rapide"""
        if self.embeddings is None:
            self.create_embeddings()
        
        # Créer l'index FAISS
        dimension = self.embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)  # Inner Product pour la similarité cosinus
        
        # Normaliser les embeddings pour la similarité cosinus
        faiss.normalize_L2(self.embeddings)
        index.add(self.embeddings)
        
        self.index = index
        return index
    
    def save_index(self):
        """Sauvegarde l'index et les embeddings"""
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        
        if self.index:
            faiss.write_index(self.index, self.index_path)
        
        if self.embeddings is not None:
            with open(self.embeddings_path, 'wb') as f:
                pickle.dump(self.embeddings, f)
    
    def load_index(self) -> bool:
        """Charge l'index et les embeddings sauvegardés"""
        try:
            if os.path.exists(self.index_path) and os.path.exists(self.embeddings_path):
                self.index = faiss.read_index(self.index_path)
                with open(self.embeddings_path, 'rb') as f:
                    self.embeddings = pickle.load(f)
                return True
        except Exception as e:
            print(f"Erreur lors du chargement de l'index: {e}")
        return False
    
    def search_profiles(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recherche les profils les plus similaires à la requête"""
        if not self.index or not self.profiles:
            if not self.load_index():
                self.load_linkedin_data()
                self.build_index()
        
        # Encoder la requête
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Rechercher dans l'index
        scores, indices = self.index.search(query_embedding, top_k)
        
        # Retourner les résultats
        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.profiles):
                profile = self.profiles[idx]
                results.append({
                    'rank': i + 1,
                    'score': float(score),
                    'profile': {
                        'name': profile.name,
                        'title': profile.title,
                        'company': profile.company,
                        'location': profile.location,
                        'summary': profile.summary[:200] + '...' if len(profile.summary) > 200 else profile.summary,
                        'skills': profile.skills[:10],  # Limiter à 10 compétences
                        'connections': profile.connections
                    }
                })
        
        return results
    
    def get_career_insights(self, user_goal: str, user_skills: List[str], sector: str) -> Dict[str, Any]:
        """Génère des insights de carrière basés sur les données LinkedIn"""
        # Construire une requête de recherche
        query = f"{user_goal} {sector} {' '.join(user_skills)}"

        # Rechercher des profils similaires
        similar_profiles = self.search_profiles(query, top_k=10)

        # Analyser les données pour générer des insights
        insights = {
            'profiles_similaires': similar_profiles[:5],
            'competences_populaires': self._extract_popular_skills(similar_profiles),
            'entreprises_cibles': self._extract_target_companies(similar_profiles),
            'parcours_types': self._extract_career_paths(similar_profiles),
            'localisations': self._extract_locations(similar_profiles)
        }

        return insights

    def get_salary_insights(self, job_title: str, location: str, experience_years: int, top_k: int = 20) -> Dict[str, Any]:
        """Génère des insights salariaux basés sur les données LinkedIn"""
        # Construire une requête de recherche pour des profils similaires
        query = f"{job_title} {location} {experience_years} ans expérience"

        # Rechercher des profils similaires
        similar_profiles = self.search_profiles(query, top_k=top_k)

        # Analyser les données pour générer des insights salariaux
        insights = {
            'profiles_similaires': similar_profiles,
            'total_profiles': len(similar_profiles),
            'competences_demandees': self._extract_popular_skills(similar_profiles),
            'entreprises_qui_recrutent': self._extract_target_companies(similar_profiles),
            'titres_similaires': self._extract_similar_titles(similar_profiles, job_title),
            'localisations_alternatives': self._extract_locations(similar_profiles),
            'niveaux_experience': self._extract_experience_levels(similar_profiles),
            'secteurs_connexes': self._extract_related_sectors(similar_profiles)
        }

        return insights

    def search_salary_benchmarks(self, job_title: str, location: str, experience_years: int) -> List[Dict[str, Any]]:
        """Recherche des profils pour benchmarking salarial"""
        # Recherche avec différentes variantes du titre de poste
        queries = [
            f"{job_title} {location}",
            f"{job_title} {experience_years} ans",
            f"{job_title}",
            f"{location} {experience_years} ans expérience"
        ]

        all_profiles = []
        for query in queries:
            profiles = self.search_profiles(query, top_k=10)
            all_profiles.extend(profiles)

        # Déduplication basée sur le nom du profil
        seen_names = set()
        unique_profiles = []
        for profile in all_profiles:
            name = profile['profile']['name']
            if name not in seen_names:
                seen_names.add(name)
                unique_profiles.append(profile)

        return unique_profiles[:20]  # Limiter à 20 profils uniques
    
    def _extract_popular_skills(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extrait les compétences les plus populaires"""
        skill_count = {}
        for profile_data in profiles:
            profile = profile_data['profile']
            for skill in profile.get('skills', []):
                skill_count[skill] = skill_count.get(skill, 0) + 1
        
        # Trier par popularité
        sorted_skills = sorted(skill_count.items(), key=lambda x: x[1], reverse=True)
        return [{'skill': skill, 'count': count} for skill, count in sorted_skills[:10]]
    
    def _extract_target_companies(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extrait les entreprises cibles"""
        company_count = {}
        for profile_data in profiles:
            profile = profile_data['profile']
            company = profile.get('company', '')
            if company:
                company_count[company] = company_count.get(company, 0) + 1
        
        sorted_companies = sorted(company_count.items(), key=lambda x: x[1], reverse=True)
        return [{'company': company, 'count': count} for company, count in sorted_companies[:10]]
    
    def _extract_career_paths(self, profiles: List[Dict[str, Any]]) -> List[str]:
        """Extrait les parcours de carrière typiques"""
        titles = []
        for profile_data in profiles:
            profile = profile_data['profile']
            title = profile.get('title', '')
            if title:
                titles.append(title)
        
        return list(set(titles))[:10]
    
    def _extract_locations(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extrait les localisations populaires"""
        location_count = {}
        for profile_data in profiles:
            profile = profile_data['profile']
            location = profile.get('location', '')
            if location:
                location_count[location] = location_count.get(location, 0) + 1

        sorted_locations = sorted(location_count.items(), key=lambda x: x[1], reverse=True)
        return [{'location': location, 'count': count} for location, count in sorted_locations[:10]]

    def _extract_similar_titles(self, profiles: List[Dict[str, Any]], target_title: str) -> List[Dict[str, Any]]:
        """Extrait les titres de poste similaires"""
        titles = {}
        target_lower = target_title.lower()

        for profile_data in profiles:
            profile = profile_data['profile']
            title = profile.get('title', '').strip()
            if title and title.lower() != target_lower:
                titles[title] = titles.get(title, 0) + 1

        # Trier par popularité
        sorted_titles = sorted(titles.items(), key=lambda x: x[1], reverse=True)
        return [{'title': title, 'count': count} for title, count in sorted_titles[:10]]

    def _extract_experience_levels(self, profiles: List[Dict[str, Any]]) -> Dict[str, int]:
        """Analyse les niveaux d'expérience des profils"""
        experience_levels = {
            'junior': 0,      # 0-2 ans
            'intermediate': 0, # 3-5 ans
            'senior': 0,      # 6-10 ans
            'expert': 0       # 10+ ans
        }

        for profile_data in profiles:
            profile = profile_data['profile']
            # Analyser le titre pour détecter le niveau d'expérience
            title = profile.get('title', '').lower()

            if any(word in title for word in ['junior', 'débutant', 'stagiaire']):
                experience_levels['junior'] += 1
            elif any(word in title for word in ['senior', 'lead', 'principal', 'expert']):
                experience_levels['senior'] += 1
            elif any(word in title for word in ['manager', 'chef', 'responsable', 'directeur']):
                experience_levels['expert'] += 1
            else:
                experience_levels['intermediate'] += 1

        return experience_levels

    def _extract_related_sectors(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extrait les secteurs connexes"""
        sectors = {}

        for profile_data in profiles:
            profile = profile_data['profile']
            company = profile.get('company', '').strip()
            if company:
                # Analyser le nom de l'entreprise pour détecter le secteur
                company_lower = company.lower()

                if any(word in company_lower for word in ['bank', 'banque', 'crédit', 'finance']):
                    sector = 'Finance/Banque'
                elif any(word in company_lower for word in ['tech', 'software', 'digital', 'it']):
                    sector = 'Technologie'
                elif any(word in company_lower for word in ['consulting', 'conseil', 'advisory']):
                    sector = 'Conseil'
                elif any(word in company_lower for word in ['telecom', 'télécommunication']):
                    sector = 'Télécommunications'
                elif any(word in company_lower for word in ['retail', 'commerce', 'vente']):
                    sector = 'Commerce/Retail'
                else:
                    sector = 'Autres'

                sectors[sector] = sectors.get(sector, 0) + 1

        # Trier par popularité
        sorted_sectors = sorted(sectors.items(), key=lambda x: x[1], reverse=True)
        return [{'sector': sector, 'count': count} for sector, count in sorted_sectors[:8]]

# Instance globale du service RAG
linkedin_rag = LinkedInRAGService()
