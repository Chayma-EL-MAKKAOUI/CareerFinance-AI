# Guide d'Utilisation - Système RAG LinkedIn

## 🚀 Démarrage Rapide

### 1. Installation Automatique
```bash
# Exécuter le script de démarrage rapide
python start_rag.py
```

Le script va automatiquement :
- ✅ Vérifier et installer les dépendances
- ✅ Vérifier la présence du fichier LinkedIn
- ✅ Configurer l'environnement
- ✅ Lancer les tests (optionnel)
- ✅ Démarrer le serveur

### 2. Installation Manuelle

#### Étape 1 : Dépendances
```bash
cd backend
pip install -r requirements_rag.txt
# ou
python install_rag.py
```

#### Étape 2 : Données LinkedIn
1. Placez votre fichier `linkedin_scraped_fixed.json` dans `backend/data/`
2. Vérifiez que le fichier contient un array de profils

#### Étape 3 : Configuration
Créez `backend/.env` avec :
```env
GEMINI_API_KEY=votre_clé_api_gemini
```

#### Étape 4 : Démarrage
```bash
cd backend
uvicorn main:app --reload
```

## 📋 Utilisation

### Interface Web
1. Accédez à `http://localhost:3000`
2. Cliquez sur l'onglet "🚀 RAG LinkedIn"
3. Cliquez sur "Accéder au Système RAG LinkedIn"

### Page RAG Dédiée
Accédez directement à `http://localhost:3000/rag`

## 🎯 Fonctionnalités Principales

### 1. Vérification du Statut
- **Localisation** : Onglet principal de la page RAG
- **Fonction** : Vérifie si le système est initialisé
- **Actions** : 
  - Voir le nombre de profils chargés
  - Initialiser le système si nécessaire
  - Rafraîchir le statut

### 2. Coaching Enrichi
- **Localisation** : Onglet "Coaching Enrichi"
- **Fonction** : Génère un plan de carrière avec données LinkedIn
- **Utilisation** :
  1. Saisissez votre objectif de carrière
  2. Listez vos compétences (séparées par des virgules)
  3. Sélectionnez votre secteur
  4. Activez/désactivez l'utilisation des données LinkedIn
  5. Cliquez sur "Générer mon plan de carrière"

**Résultat** : Plan détaillé avec :
- Étapes de carrière basées sur des profils similaires
- Compétences recommandées du marché
- Entreprises cibles identifiées
- Insights LinkedIn spécifiques

### 3. Recherche de Profils
- **Localisation** : Onglet "Recherche Profils"
- **Fonction** : Trouve des professionnels similaires
- **Utilisation** :
  1. Saisissez une requête (ex: "développeur React senior")
  2. Cliquez sur rechercher
  3. Explorez les profils similaires avec scores de similarité

### 4. Insights Sectoriels
- **Localisation** : Onglet "Insights Secteur"
- **Statut** : En développement
- **Fonction Future** : Analyse des tendances par secteur

## 🔧 API REST

### Endpoints Disponibles

#### Statut du Système
```http
GET /api/rag/status
```
**Réponse** :
```json
{
  "isInitialized": true,
  "profilesCount": 1500,
  "indexExists": true,
  "message": "RAG initialisé avec 1500 profils"
}
```

#### Initialisation
```http
POST /api/rag/initialize
```

#### Coaching Enrichi
```http
POST /api/rag/enhanced-coaching
Content-Type: application/json

{
  "goal": "Devenir développeur senior",
  "skills": ["JavaScript", "React", "Node.js"],
  "sector": "Développement web",
  "useLinkedInData": true
}
```

#### Recherche de Profils
```http
POST /api/rag/search-profiles
Content-Type: application/json

{
  "query": "développeur React senior",
  "topK": 10
}
```

#### Analyse de Compétences
```http
POST /api/rag/analyze-skills
Content-Type: application/json

{
  "skills": ["JavaScript", "React"],
  "sector": "Développement web"
}
```

## 🐛 Résolution de Problèmes

### Problème : "Système RAG non initialisé"
**Solution** :
1. Vérifiez que le fichier LinkedIn est dans `backend/data/`
2. Cliquez sur "Initialiser le système RAG"
3. Attendez la fin de la création de l'index

### Problème : "Fichier LinkedIn non trouvé"
**Solution** :
1. Vérifiez le chemin : `backend/data/linkedin_scraped_fixed.json`
2. Vérifiez les permissions de lecture
3. Vérifiez que c'est un JSON valide

### Problème : "Erreur Gemini API"
**Solution** :
1. Vérifiez votre clé API dans `backend/.env`
2. Vérifiez les quotas de votre compte Google AI
3. Testez la clé avec un appel simple

### Problème : Recherche lente
**Solution** :
1. L'index FAISS est-il créé ? (vérifiez le statut)
2. Réduisez le nombre de résultats (topK)
3. Vérifiez la mémoire disponible

## 💡 Conseils d'Utilisation

### Pour de Meilleurs Résultats
1. **Objectifs Spécifiques** : "Devenir Tech Lead en 2 ans" plutôt que "évoluer"
2. **Compétences Détaillées** : Listez toutes vos compétences pertinentes
3. **Secteur Précis** : "Développement web frontend" plutôt que "IT"

### Recherche de Profils
1. **Termes Métier** : Utilisez le vocabulaire du secteur
2. **Combinaisons** : "data scientist python machine learning"
3. **Niveaux** : Précisez "junior", "senior", "lead"

### Optimisation Performance
1. **Cache** : L'index est sauvegardé après création
2. **Mémoire** : Minimum 2GB RAM recommandé
3. **Réseau** : Connexion stable pour Gemini API

## 📊 Métriques et Monitoring

### Temps de Réponse Typiques
- **Recherche de profils** : <100ms
- **Coaching enrichi** : 3-5 secondes
- **Initialisation** : 2-5 minutes (selon taille des données)

### Utilisation Mémoire
- **Embeddings** : ~500MB pour 1000 profils
- **Index FAISS** : ~100MB pour 1000 profils
- **Total** : ~1GB pour un dataset moyen

## 🔄 Mise à Jour des Données

### Nouveau Fichier LinkedIn
1. Remplacez le fichier dans `backend/data/`
2. Supprimez les anciens index : `rm backend/data/*.faiss backend/data/*.pkl`
3. Relancez l'initialisation

### Mise à Jour Incrémentale
Fonctionnalité en développement pour ajouter de nouveaux profils sans recréer tout l'index.

## 📞 Support

### Logs de Debug
```python
# Dans le code Python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Tests Automatiques
```bash
cd backend
python test_rag.py
```

### Vérification Manuelle
1. Testez chaque endpoint via l'interface
2. Vérifiez les logs du serveur
3. Consultez la documentation API : `http://localhost:8000/docs`
