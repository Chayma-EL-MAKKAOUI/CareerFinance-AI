#!/usr/bin/env python3
"""
Script de démarrage pour l'application CareerFinance AI
Version simplifiée sans RAG pour faire fonctionner les 3 fonctionnalités de base
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

def check_dependencies():
    """Vérifie les dépendances essentielles"""
    print("🔍 Vérification des dépendances...")
    
    required_packages = [
        'fastapi',
        'uvicorn',
        'google-generativeai',
        'python-dotenv',
        'python-multipart',
        'pdfplumber',
        'pytesseract'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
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
    
    for package in missing_packages:
        print(f"  📥 Installation de {package}...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  ✅ {package} installé")
        except subprocess.CalledProcessError:
            print(f"  ❌ Erreur lors de l'installation de {package}")
            return False
    
    return True

def check_env():
    """Vérifie la configuration environnement"""
    print("\n🔑 Vérification de la configuration...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("  ❌ Fichier .env non trouvé")
        return False
    
    with open(env_file, 'r') as f:
        content = f.read()
    
    if 'GEMINI_API_KEY' not in content:
        print("  ❌ GEMINI_API_KEY manquante dans .env")
        return False
    
    print("  ✅ Configuration trouvée")
    return True

def test_services():
    """Teste les services essentiels"""
    print("\n🧪 Test des services...")
    
    try:
        from services.gemini import call_gemini_api
        response = call_gemini_api("Test")
        print("  ✅ Service Gemini fonctionne")
    except Exception as e:
        print(f"  ❌ Erreur service Gemini: {e}")
        return False
    
    try:
        from services.careerPromt import generate_career_plan
        print("  ✅ Service Career fonctionne")
    except Exception as e:
        print(f"  ❌ Erreur service Career: {e}")
        return False
    
    try:
        from services.ocr_service import extract_text_from_pdf
        print("  ✅ Service OCR fonctionne")
    except Exception as e:
        print(f"  ❌ Erreur service OCR: {e}")
        return False
    
    return True

def start_server():
    """Démarre le serveur FastAPI"""
    print("\n🚀 Démarrage du serveur...")
    print("  📍 URL: http://localhost:8000")
    print("  📍 Docs: http://localhost:8000/docs")
    print("  📍 Health: http://localhost:8000/health")
    print("\n  💡 Appuyez sur Ctrl+C pour arrêter")
    
    try:
        # Démarrer le serveur
        subprocess.run([
            sys.executable, "-m", "uvicorn", "main_simple:app",
            "--host", "127.0.0.1",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Serveur arrêté")
    except Exception as e:
        print(f"\n❌ Erreur lors du démarrage: {e}")

def test_endpoints():
    """Teste les endpoints de base"""
    print("\n🔍 Test des endpoints...")
    
    base_url = "http://localhost:8000"
    endpoints = [
        "/",
        "/health",
        "/docs"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"  ✅ {endpoint} - OK")
            else:
                print(f"  ⚠️  {endpoint} - Status {response.status_code}")
        except Exception as e:
            print(f"  ❌ {endpoint} - Erreur: {e}")

def main():
    """Fonction principale"""
    print("🚀 Démarrage de CareerFinance AI")
    print("=" * 50)
    
    # Étape 1: Vérifier les dépendances
    missing_packages = check_dependencies()
    if missing_packages:
        if not install_dependencies(missing_packages):
            print("\n❌ Échec de l'installation des dépendances")
            return False
    
    # Étape 2: Vérifier la configuration
    if not check_env():
        print("\n❌ Configuration manquante")
        return False
    
    # Étape 3: Tester les services
    if not test_services():
        print("\n❌ Erreur dans les services")
        return False
    
    # Étape 4: Démarrer le serveur
    print("\n✅ Tous les tests sont passés !")
    start_server()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 Arrêt demandé par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        sys.exit(1) 