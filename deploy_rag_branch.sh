#!/bin/bash

# Script de déploiement RAG pour CareerFinance-AI
# Ajoute le système RAG dans une nouvelle branche

set -e

echo "🚀 Déploiement du système RAG LinkedIn dans une nouvelle branche"
echo "================================================================"

# Configuration Git
REPO_URL="https://github.com/tbkhadija/CareerFinance-AI.git"
BRANCH_NAME="feature/rag-linkedin-system"

# Vérifier si Git est installé
if ! command -v git &> /dev/null; then
    echo "❌ Git n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si le répertoire est déjà un repo Git
if [ ! -d ".git" ]; then
    echo "📁 Initialisation du repository Git..."
    git init
    git remote add origin $REPO_URL
fi

# Vérifier le statut actuel
echo "📊 Statut actuel du repository..."
git status

# Créer et basculer vers la nouvelle branche
echo "🌿 Création de la branche: $BRANCH_NAME"
git checkout -b $BRANCH_NAME

# Ajouter tous les fichiers
echo "📦 Ajout des fichiers au staging..."
git add .

# Commit avec message descriptif
echo "💾 Création du commit..."
git commit -m "feat: Implémentation du système RAG LinkedIn

- Ajout du service RAG avec 50 profils LinkedIn
- Intégration dans le coaching de carrière
- Analyse salariale enrichie avec données LinkedIn
- Interface utilisateur avec indicateurs RAG
- Fallback automatique vers le mode classique
- Tests complets du système RAG
- Documentation complète d'utilisation

Technologies:
- sentence-transformers pour les embeddings
- FAISS pour l'index de recherche
- Gemini AI pour la génération
- FastAPI pour l'API REST"

# Pousser la branche vers GitHub
echo "🚀 Poussage vers GitHub..."
git push -u origin $BRANCH_NAME

echo ""
echo "✅ Déploiement terminé !"
echo "📋 Résumé:"
echo "   - Branche créée: $BRANCH_NAME"
echo "   - Repository: $REPO_URL"
echo "   - Système RAG intégré avec succès"
echo ""
echo "🔗 Pour créer une Pull Request:"
echo "   https://github.com/tbkhadija/CareerFinance-AI/compare/main...$BRANCH_NAME"
echo ""
echo "📝 Prochaines étapes:"
echo "   1. Vérifier les changements sur GitHub"
echo "   2. Créer une Pull Request"
echo "   3. Tester le système RAG"
echo "   4. Fusionner après validation" 