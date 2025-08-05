#!/usr/bin/env python3
"""
Script de démarrage rapide pour le système RAG LinkedIn
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_banner():
    """Affiche la bannière de démarrage"""
    print("=" * 60)
    print("🚀 SYSTÈME RAG LINKEDIN - DÉMARRAGE RAPIDE")
    print("=" * 60)
    print()

def check_file_exists(file_path):
    """Vérifie si un fichier existe"""
    return os.path.exists(file_path)

def check_dependencies():
    """Vérifie les dépendances Python"""
    print("🔍 Vérification des dépendances...")
    
    required_packages = [
        'fastapi',
        'uvicorn',
        'sentence_transformers',
        'faiss',
        'numpy',
        'google.generativeai'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'google.generativeai':
                import google.generativeai
            else:
                __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MANQUANT")
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies(missing_packages):
    """Installe les dépendances manquantes"""
    if not missing_packages:
        return True
    
    print(f"\n📦 Installation de {len(missing_packages)} dépendances manquantes...")
    
    # Mapping des noms de packages
    package_mapping = {
        'faiss': 'faiss-cpu',
        'google.generativeai': 'google-generativeai'
    }
    
    for package in missing_packages:
        pip_package = package_mapping.get(package, package)
        print(f"  📥 Installation de {pip_package}...")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", pip_package
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  ✅ {pip_package} installé")
        except subprocess.CalledProcessError:
            print(f"  ❌ Erreur lors de l'installation de {pip_package}")
            return False
    
    return True

def check_data_file():
    """Vérifie la présence du fichier de données LinkedIn"""
    data_file = "backend/data/linkedin_scraped_fixed.json"
    
    print(f"\n📄 Vérification du fichier de données...")
    
    if not check_file_exists(data_file):
        print(f"  ❌ Fichier non trouvé: {data_file}")
        print(f"  💡 Veuillez placer votre fichier linkedin_scraped_fixed.json dans backend/data/")
        return False
    
    # Vérifier que c'est un JSON valide
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, list) and len(data) > 0:
            print(f"  ✅ Fichier valide avec {len(data)} profils")
            return True
        else:
            print(f"  ❌ Fichier invalide (doit être un array de profils)")
            return False
            
    except json.JSONDecodeError:
        print(f"  ❌ Fichier JSON invalide")
        return False
    except Exception as e:
        print(f"  ❌ Erreur lors de la lecture: {e}")
        return False

def check_env_file():
    """Vérifie la présence du fichier .env avec la clé Gemini"""
    env_file = "backend/.env"
    
    print(f"\n🔑 Vérification de la configuration...")
    
    if not check_file_exists(env_file):
        print(f"  ⚠️  Fichier .env non trouvé")
        print(f"  💡 Créez backend/.env avec GEMINI_API_KEY=votre_clé")
        return False
    
    # Vérifier la présence de la clé Gemini
    try:
        with open(env_file, 'r') as f:
            content = f.read()
        
        if 'GEMINI_API_KEY' in content:
            print(f"  ✅ Configuration trouvée")
            return True
        else:
            print(f"  ❌ GEMINI_API_KEY manquant dans .env")
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur lors de la lecture de .env: {e}")
        return False

def create_directories():
    """Crée les répertoires nécessaires"""
    print(f"\n📁 Création des répertoires...")
    
    directories = [
        "backend/data",
        "backend/services",
        "backend/routers"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  ✅ {directory}")

def run_tests():
    """Lance les tests du système RAG"""
    print(f"\n🧪 Lancement des tests...")
    
    try:
        # Changer vers le répertoire backend
        os.chdir("backend")
        
        # Lancer le script de test
        result = subprocess.run([
            sys.executable, "test_rag.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("  ✅ Tests réussis")
            return True
        else:
            print("  ❌ Tests échoués")
            print(result.stdout)
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur lors des tests: {e}")
        return False
    finally:
        # Revenir au répertoire racine
        os.chdir("..")

def start_server():
    """Démarre le serveur de développement"""
    print(f"\n🚀 Démarrage du serveur...")
    print(f"  📍 Backend: http://localhost:8000")
    print(f"  📍 Frontend: http://localhost:3000")
    print(f"  📍 RAG Interface: http://localhost:3000/rag")
    print(f"\n  💡 Appuyez sur Ctrl+C pour arrêter")
    
    try:
        os.chdir("backend")
        subprocess.run([
            sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"
        ])
    except KeyboardInterrupt:
        print(f"\n\n👋 Serveur arrêté")
    except Exception as e:
        print(f"\n❌ Erreur lors du démarrage: {e}")
    finally:
        os.chdir("..")

def main():
    """Fonction principale"""
    print_banner()
    
    # Étape 1: Créer les répertoires
    create_directories()
    
    # Étape 2: Vérifier les dépendances
    missing_packages = check_dependencies()
    if missing_packages:
        if not install_dependencies(missing_packages):
            print("\n❌ Échec de l'installation des dépendances")
            return False
    
    # Étape 3: Vérifier le fichier de données
    if not check_data_file():
        print("\n❌ Fichier de données LinkedIn manquant")
        print("   Placez linkedin_scraped_fixed.json dans backend/data/ et relancez")
        return False
    
    # Étape 4: Vérifier la configuration
    if not check_env_file():
        print("\n⚠️  Configuration incomplète")
        print("   Le système fonctionnera en mode dégradé sans Gemini")
    
    # Étape 5: Lancer les tests (optionnel)
    print(f"\n🤔 Voulez-vous lancer les tests ? (y/N): ", end="")
    response = input().strip().lower()
    
    if response in ['y', 'yes', 'oui']:
        if not run_tests():
            print("\n⚠️  Tests échoués, mais vous pouvez continuer")
    
    # Étape 6: Démarrer le serveur
    print(f"\n✅ Prêt à démarrer !")
    print(f"\n🤔 Voulez-vous démarrer le serveur maintenant ? (Y/n): ", end="")
    response = input().strip().lower()
    
    if response not in ['n', 'no', 'non']:
        start_server()
    else:
        print(f"\n💡 Pour démarrer manuellement:")
        print(f"   cd backend && uvicorn main:app --reload")
        print(f"   Puis accédez à http://localhost:3000/rag")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n👋 Arrêt demandé par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        sys.exit(1)
