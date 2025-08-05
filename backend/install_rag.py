#!/usr/bin/env python3
"""
Script d'installation pour le système RAG LinkedIn
"""

import subprocess
import sys
import os

def install_package(package):
    """Installe un package Python"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def check_package(package_name):
    """Vérifie si un package est installé"""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False

def main():
    """Installation des dépendances RAG"""
    print("🚀 Installation des dépendances pour le système RAG LinkedIn")
    print("="*60)
    
    # Liste des packages requis
    packages = [
        ("sentence-transformers", "sentence_transformers"),
        ("faiss-cpu", "faiss"),
        ("numpy", "numpy"),
        ("scikit-learn", "sklearn")
    ]
    
    # Vérifier et installer les packages
    for package_pip, package_import in packages:
        print(f"\n🔍 Vérification de {package_pip}...")
        
        if check_package(package_import):
            print(f"✅ {package_pip} est déjà installé")
        else:
            print(f"📦 Installation de {package_pip}...")
            if install_package(package_pip):
                print(f"✅ {package_pip} installé avec succès")
            else:
                print(f"❌ Erreur lors de l'installation de {package_pip}")
                return False
    
    print("\n" + "="*60)
    print("✅ Toutes les dépendances RAG sont installées !")
    
    # Vérifier la présence du fichier de données
    data_file = "backend/data/linkedin_scraped_fixed.json"
    if os.path.exists(data_file):
        print(f"✅ Fichier de données LinkedIn trouvé: {data_file}")
    else:
        print(f"⚠️  Fichier de données LinkedIn non trouvé: {data_file}")
        print("   Assurez-vous de placer le fichier linkedin_scraped_fixed.json dans backend/data/")
    
    print("\n🎯 Prochaines étapes:")
    print("1. Assurez-vous que le fichier linkedin_scraped_fixed.json est dans backend/data/")
    print("2. Lancez le serveur FastAPI: uvicorn main:app --reload")
    print("3. Testez l'endpoint: POST /api/rag/initialize")
    print("4. Ou lancez le script de test: python test_rag.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
