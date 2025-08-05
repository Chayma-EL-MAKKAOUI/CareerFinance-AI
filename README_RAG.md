# Système RAG LinkedIn pour Coaching de Carrière

## 🎯 Vue d'ensemble

Ce système RAG (Retrieval-Augmented Generation) enrichit votre application de coaching de carrière avec des données LinkedIn réelles. Il combine la puissance de l'IA générative (Gemini) avec des insights basés sur des profils professionnels réels pour fournir des recommandations de carrière personnalisées et basées sur le marché.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Données       │
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│   LinkedIn      │
│                 │    │                 │    │   (JSON)        │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • RAGStatus     │    │ • RAG Service   │    │ • Profils       │
│ • ProfileSearch │    │ • Enhanced      │    │ • Expériences   │
│ • CoachingForm  │    │   Career        │    │ • Compétences   │
│ • Insights      │    │ • Embeddings    │    │ • Entreprises   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                       ┌─────────────────┐
                       │   Technologies  │
                       │                 │
                       │ • FAISS Index   │
                       │ • Sentence      │
                       │   Transformers  │
                       │ • Gemini AI     │
                       └─────────────────┘
```

## 🚀 Installation et Configuration

### 1. Prérequis

```bash
# Backend
cd backend
pip install -r requirements_rag.txt

# Ou utiliser le script d'installation
python install_rag.py
```

### 2. Préparation des données

1. Placez votre fichier `linkedin_scraped_fixed.json` dans `backend/data/`
2. Le fichier doit contenir un array de profils LinkedIn avec la structure :

```json
[
  {
    "nom": "Nom Prénom",
    "titre": "Poste actuel",
    "experience": [
      {
        "poste": "Titre du poste",
        "entreprise": "Nom entreprise",
        "periode": "Dates",
        "localisation": "Lieu",
        "description": "Description"
      }
    ],
    "formation": "Texte formation",
    "competences": ["Compétence 1", "Compétence 2"]
  }
]
```

### 3. Initialisation

1. Démarrez le serveur backend :
```bash
cd backend
uvicorn main:app --reload
```

2. Accédez à la page RAG : `http://localhost:3000/rag`

3. Cliquez sur "Initialiser le système RAG" pour :
   - Charger les données LinkedIn
   - Créer les embeddings
   - Construire l'index FAISS

## 📋 Fonctionnalités

### 🎯 Coaching Enrichi
- **Plan de carrière personnalisé** basé sur des profils similaires
- **Recommandations de compétences** issues de l'analyse du marché
- **Entreprises cibles** identifiées dans les données LinkedIn
- **Salaires estimés** plus précis grâce aux données réelles

### 🔍 Recherche de Profils
- **Recherche sémantique** dans la base de profils LinkedIn
- **Scoring de similarité** pour identifier les profils pertinents
- **Filtrage par compétences** et secteurs d'activité

### 📊 Insights Sectoriels
- **Compétences populaires** par secteur
- **Entreprises leaders** dans chaque domaine
- **Tendances de carrière** basées sur les données réelles

## 🛠️ API Endpoints

### Statut et Initialisation
```http
GET /api/rag/status
POST /api/rag/initialize
```

### Coaching Enrichi
```http
POST /api/rag/enhanced-coaching
{
  "goal": "Devenir développeur senior",
  "skills": ["JavaScript", "React", "Node.js"],
  "sector": "Développement web",
  "useLinkedInData": true
}
```

### Recherche de Profils
```http
POST /api/rag/search-profiles
{
  "query": "développeur React senior",
  "topK": 10
}
```

### Analyse de Compétences
```http
POST /api/rag/analyze-skills
{
  "skills": ["JavaScript", "React"],
  "sector": "Développement web"
}
```

## 🧪 Tests

### Test automatique
```bash
cd backend
python test_rag.py
```

### Test manuel via l'interface
1. Accédez à `/rag`
2. Vérifiez le statut du système
3. Testez le coaching enrichi
4. Explorez la recherche de profils

## 📈 Performance

### Métriques typiques
- **Chargement des données** : ~30 secondes pour 1000 profils
- **Création des embeddings** : ~2 minutes pour 1000 profils
- **Recherche** : <100ms par requête
- **Génération de plan** : 3-5 secondes avec Gemini

### Optimisations
- Index FAISS sauvegardé pour éviter la recréation
- Embeddings mis en cache
- Recherche vectorielle optimisée

## 🔧 Configuration Avancée

### Variables d'environnement
```env
GEMINI_API_KEY=your_gemini_api_key
RAG_DATA_PATH=backend/data/linkedin_scraped_fixed.json
RAG_INDEX_PATH=backend/data/linkedin_index.faiss
```

### Personnalisation du modèle
```python
# Dans rag_service.py
self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Modèle par défaut
# Alternatives :
# - 'all-mpnet-base-v2' (plus précis, plus lent)
# - 'distilbert-base-nli-mean-tokens' (plus rapide)
```

## 🐛 Dépannage

### Problèmes courants

1. **"Fichier LinkedIn non trouvé"**
   - Vérifiez que `linkedin_scraped_fixed.json` est dans `backend/data/`
   - Vérifiez les permissions de lecture

2. **"Erreur lors de la création des embeddings"**
   - Vérifiez que sentence-transformers est installé
   - Vérifiez la mémoire disponible (>2GB recommandé)

3. **"Index FAISS non trouvé"**
   - Relancez l'initialisation
   - Vérifiez les permissions d'écriture dans `backend/data/`

4. **"Erreur Gemini API"**
   - Vérifiez votre clé API dans `.env`
   - Vérifiez les quotas de l'API

### Logs de débogage
```python
# Activer les logs détaillés
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🚀 Déploiement

### Production
1. Utilisez un modèle d'embedding plus robuste
2. Configurez un cache Redis pour les embeddings
3. Utilisez une base de données vectorielle (Pinecone, Weaviate)
4. Implémentez la mise à jour incrémentale des données

### Monitoring
- Surveillez l'utilisation mémoire
- Trackez les temps de réponse
- Monitorer les erreurs API Gemini

## 📚 Ressources

- [Documentation FAISS](https://faiss.ai/)
- [Sentence Transformers](https://www.sbert.net/)
- [Gemini API](https://ai.google.dev/)
- [RAG Best Practices](https://docs.llamaindex.ai/en/stable/getting_started/concepts.html)

## 🤝 Contribution

1. Fork le projet
2. Créez une branche feature
3. Testez vos modifications
4. Soumettez une pull request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier LICENSE pour plus de détails.
