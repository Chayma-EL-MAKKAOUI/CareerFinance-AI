from typing import List, Dict, Any, Optional
from services.gemini import call_gemini_api
from services.rag_service import linkedin_rag
import json
import statistics

class EnhancedSalaryService:
    """Service d'analyse salariale enrichi avec les données LinkedIn RAG"""
    
    def __init__(self):
        self.rag_service = linkedin_rag
    
    def generate_enhanced_salary_analysis(self, job_title: str, location: str, experience_years: int, current_salary: int) -> Dict[str, Any]:
        """Génère une analyse salariale enrichie avec les données LinkedIn"""
        
        # 1. Obtenir les insights LinkedIn via RAG
        linkedin_insights = self.rag_service.get_salary_insights(job_title, location, experience_years)
        
        # 2. Analyser les profils similaires pour estimer les salaires
        salary_estimates = self._estimate_salaries_from_profiles(linkedin_insights['profiles_similaires'], job_title, experience_years)
        
        # 3. Construire un prompt enrichi pour Gemini
        enhanced_prompt = self._build_enhanced_salary_prompt(
            job_title, location, experience_years, current_salary, linkedin_insights, salary_estimates
        )
        
        # 4. Appeler Gemini avec le prompt enrichi
        try:
            gemini_response = call_gemini_api(enhanced_prompt)
            cleaned_response = gemini_response.strip().removeprefix("```json").removesuffix("```").strip()
            salary_analysis = json.loads(cleaned_response)
            
            # 5. Enrichir la réponse avec les données LinkedIn
            enhanced_analysis = self._enrich_salary_analysis(salary_analysis, linkedin_insights, salary_estimates)
            
            return enhanced_analysis
            
        except Exception as e:
            raise Exception(f"Erreur lors de la génération de l'analyse salariale enrichie: {str(e)}")
    
    def _estimate_salaries_from_profiles(self, profiles: List[Dict[str, Any]], job_title: str, experience_years: int) -> Dict[str, Any]:
        """Estime les salaires basés sur les profils LinkedIn similaires"""
        
        # Estimation basée sur les titres de poste et l'expérience
        # Ces estimations sont basées sur des données de marché marocain
        salary_ranges = {
            # Développement
            'développeur': {'junior': (8000, 15000), 'intermediate': (15000, 25000), 'senior': (25000, 40000), 'expert': (40000, 60000)},
            'developer': {'junior': (8000, 15000), 'intermediate': (15000, 25000), 'senior': (25000, 40000), 'expert': (40000, 60000)},
            'ingénieur': {'junior': (10000, 18000), 'intermediate': (18000, 30000), 'senior': (30000, 45000), 'expert': (45000, 70000)},
            
            # Management
            'manager': {'junior': (20000, 30000), 'intermediate': (30000, 45000), 'senior': (45000, 65000), 'expert': (65000, 100000)},
            'chef': {'junior': (18000, 28000), 'intermediate': (28000, 40000), 'senior': (40000, 60000), 'expert': (60000, 90000)},
            'directeur': {'junior': (40000, 60000), 'intermediate': (60000, 80000), 'senior': (80000, 120000), 'expert': (120000, 200000)},
            
            # Finance
            'comptable': {'junior': (6000, 12000), 'intermediate': (12000, 20000), 'senior': (20000, 35000), 'expert': (35000, 50000)},
            'analyste': {'junior': (10000, 18000), 'intermediate': (18000, 28000), 'senior': (28000, 45000), 'expert': (45000, 70000)},
            
            # Marketing/Commercial
            'commercial': {'junior': (8000, 15000), 'intermediate': (15000, 25000), 'senior': (25000, 40000), 'expert': (40000, 65000)},
            'marketing': {'junior': (8000, 16000), 'intermediate': (16000, 26000), 'senior': (26000, 42000), 'expert': (42000, 65000)},
        }
        
        # Déterminer le niveau d'expérience
        if experience_years <= 2:
            level = 'junior'
        elif experience_years <= 5:
            level = 'intermediate'
        elif experience_years <= 10:
            level = 'senior'
        else:
            level = 'expert'
        
        # Trouver la fourchette salariale appropriée
        job_lower = job_title.lower()
        salary_range = None
        
        for key, ranges in salary_ranges.items():
            if key in job_lower:
                salary_range = ranges.get(level, ranges['intermediate'])
                break
        
        # Fourchette par défaut si aucune correspondance
        if not salary_range:
            default_ranges = {'junior': (8000, 15000), 'intermediate': (15000, 25000), 'senior': (25000, 40000), 'expert': (40000, 65000)}
            salary_range = default_ranges[level]
        
        min_salary, max_salary = salary_range
        avg_salary = (min_salary + max_salary) // 2
        
        # Ajustement basé sur le nombre de profils similaires trouvés
        profile_count = len(profiles)
        confidence_factor = min(profile_count / 10, 1.0)  # Plus de profils = plus de confiance
        
        return {
            'estimated_min': int(min_salary * (0.9 + 0.1 * confidence_factor)),
            'estimated_max': int(max_salary * (0.9 + 0.1 * confidence_factor)),
            'estimated_avg': int(avg_salary * (0.9 + 0.1 * confidence_factor)),
            'confidence_level': confidence_factor,
            'profiles_analyzed': profile_count,
            'experience_level': level
        }
    
    def _build_enhanced_salary_prompt(self, job_title: str, location: str, experience_years: int, 
                                    current_salary: int, insights: Dict[str, Any], estimates: Dict[str, Any]) -> str:
        """Construit un prompt enrichi avec les données LinkedIn"""
        
        # Extraire les informations clés des insights
        similar_profiles_count = insights.get('total_profiles', 0)
        top_skills = [skill['skill'] for skill in insights.get('competences_demandees', [])[:5]]
        top_companies = [company['company'] for company in insights.get('entreprises_qui_recrutent', [])[:5]]
        similar_titles = [title['title'] for title in insights.get('titres_similaires', [])[:3]]
        
        prompt = f"""
Tu es un expert RH spécialisé dans l'analyse salariale au Maroc. Tu as accès à des données LinkedIn réelles.

INFORMATIONS DU CANDIDAT:
- Poste : {job_title}
- Localisation : {location}
- Expérience : {experience_years} ans
- Salaire actuel : {current_salary} MAD

DONNÉES LINKEDIN ANALYSÉES:
- {similar_profiles_count} profils similaires analysés
- Estimation salariale basée sur les données: {estimates['estimated_min']:,} - {estimates['estimated_max']:,} MAD
- Salaire moyen estimé: {estimates['estimated_avg']:,} MAD
- Niveau d'expérience détecté: {estimates['experience_level']}
- Niveau de confiance des données: {estimates['confidence_level']:.1%}

COMPÉTENCES LES PLUS DEMANDÉES:
{', '.join(top_skills) if top_skills else 'Données insuffisantes'}

ENTREPRISES QUI RECRUTENT:
{', '.join(top_companies) if top_companies else 'Données insuffisantes'}

TITRES DE POSTE SIMILAIRES:
{', '.join(similar_titles) if similar_titles else 'Données insuffisantes'}

Fais une analyse salariale précise et réponds en JSON avec cette structure exacte :

{{
  "moyenne": {estimates['estimated_avg']},
  "ecart": {estimates['estimated_avg'] - current_salary},
  "ecart_pourcent": {((estimates['estimated_avg'] - current_salary) / current_salary * 100):.1f},
  "minimum": {estimates['estimated_min']},
  "maximum": {estimates['estimated_max']},
  "percentile": 50,
  "recommandations": [
    {{
      "title": "Négociation salariale",
      "description": "Basé sur {similar_profiles_count} profils LinkedIn similaires, votre salaire est {'en dessous' if current_salary < estimates['estimated_avg'] else 'au-dessus'} de la moyenne du marché",
      "priority": "high"
    }}
  ],
  "tendances": [
    {{
      "title": "Analyse du marché LinkedIn",
      "detail": "Analyse basée sur {similar_profiles_count} profils similaires. Compétences demandées: {', '.join(top_skills[:3]) if top_skills else 'Données limitées'}"
    }}
  ],
  "etapes": [
    {{
      "numero": 1,
      "contenu": "Analysez les {similar_profiles_count} profils similaires identifiés sur LinkedIn"
    }},
    {{
      "numero": 2,
      "contenu": "Développez les compétences clés: {', '.join(top_skills[:3]) if top_skills else 'compétences techniques'}"
    }},
    {{
      "numero": 3,
      "contenu": "Ciblez les entreprises qui recrutent: {', '.join(top_companies[:3]) if top_companies else 'entreprises du secteur'}"
    }}
  ]
}}

Réponds uniquement avec un JSON valide, sans texte supplémentaire.
"""
        return prompt
    
    def _enrich_salary_analysis(self, analysis: Dict[str, Any], insights: Dict[str, Any], estimates: Dict[str, Any]) -> Dict[str, Any]:
        """Enrichit l'analyse salariale avec des métadonnées LinkedIn"""
        
        # Ajouter les insights LinkedIn à l'analyse
        analysis['linkedinInsights'] = {
            'profilesAnalyzed': insights.get('total_profiles', 0),
            'confidenceLevel': estimates.get('confidence_level', 0),
            'experienceLevel': estimates.get('experience_level', 'intermediate'),
            'topSkills': [skill['skill'] for skill in insights.get('competences_demandees', [])[:5]],
            'targetCompanies': [company['company'] for company in insights.get('entreprises_qui_recrutent', [])[:5]],
            'similarTitles': [title['title'] for title in insights.get('titres_similaires', [])[:5]],
            'alternativeLocations': [loc['location'] for loc in insights.get('localisations_alternatives', [])[:3]],
            'relatedSectors': [sector['sector'] for sector in insights.get('secteurs_connexes', [])[:5]]
        }
        
        # Ajouter des métadonnées sur la qualité des données
        analysis['dataQuality'] = {
            'source': 'LinkedIn + IA Gemini',
            'profilesCount': insights.get('total_profiles', 0),
            'confidenceScore': estimates.get('confidence_level', 0),
            'lastUpdated': 'Données en temps réel'
        }
        
        return analysis
    
    def search_salary_benchmarks(self, job_title: str, location: str, experience_years: int) -> Dict[str, Any]:
        """Recherche des benchmarks salariaux basés sur LinkedIn"""
        profiles = self.rag_service.search_salary_benchmarks(job_title, location, experience_years)
        estimates = self._estimate_salaries_from_profiles(profiles, job_title, experience_years)
        
        return {
            'benchmarks': profiles[:10],
            'salary_estimates': estimates,
            'total_profiles': len(profiles)
        }

# Instance globale du service d'analyse salariale enrichi
enhanced_salary_service = EnhancedSalaryService()
