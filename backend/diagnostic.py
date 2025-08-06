#!/usr/bin/env python3
"""
Script de diagnostic pour identifier les problèmes dans l'application
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Teste tous les imports nécessaires"""
    print("🔍 Test des imports...")
    
    try:
        from fastapi import FastAPI
        print("✅ FastAPI importé")
    except Exception as e:
        print(f"❌ Erreur FastAPI: {e}")
        return False
    
    try:
        from services.gemini import call_gemini_api
        print("✅ Service Gemini importé")
    except Exception as e:
        print(f"❌ Erreur Gemini: {e}")
        return False
    
    try:
        from services.careerPromt import generate_career_plan
        print("✅ Service Career importé")
    except Exception as e:
        print(f"❌ Erreur Career: {e}")
        return False
    
    try:
        from services.ocr_service import extract_text_from_pdf
        print("✅ Service OCR importé")
    except Exception as e:
        print(f"❌ Erreur OCR: {e}")
        return False
    
    try:
        from routers import coaching, salary, documents
        print("✅ Routes importées")
    except Exception as e:
        print(f"❌ Erreur Routes: {e}")
        return False
    
    return True

def test_env():
    """Teste la configuration environnement"""
    print("\n🔍 Test de la configuration...")
    
    # Vérifier le fichier .env
    env_file = Path(".env")
    if env_file.exists():
        print("✅ Fichier .env trouvé")
        with open(env_file, 'r') as f:
            content = f.read()
            if "GEMINI_API_KEY" in content:
                print("✅ GEMINI_API_KEY trouvée")
            else:
                print("❌ GEMINI_API_KEY manquante")
                return False
    else:
        print("❌ Fichier .env manquant")
        return False
    
    return True

def test_gemini_api():
    """Teste l'API Gemini"""
    print("\n🔍 Test de l'API Gemini...")
    
    try:
        from services.gemini import call_gemini_api
        response = call_gemini_api("Réponds simplement 'OK'")
        print(f"✅ API Gemini fonctionne: {response[:50]}...")
        return True
    except Exception as e:
        print(f"❌ Erreur API Gemini: {e}")
        return False

def test_app_creation():
    """Teste la création de l'app FastAPI"""
    print("\n🔍 Test de création de l'app...")
    
    try:
        from main import app
        print("✅ App FastAPI créée avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur création app: {e}")
        return False

def main():
    """Fonction principale de diagnostic"""
    print("🚀 Diagnostic de l'application CareerFinance AI")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_env),
        ("API Gemini", test_gemini_api),
        ("App FastAPI", test_app_creation)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Test: {test_name}")
        print("-" * 30)
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ Erreur inattendue: {e}")
            results.append((test_name, False))
    
    # Résumé
    print("\n" + "=" * 50)
    print("📊 RÉSUMÉ DU DIAGNOSTIC")
    print("=" * 50)
    
    for test_name, success in results:
        status = "✅ RÉUSSI" if success else "❌ ÉCHOUÉ"
        print(f"{test_name}: {status}")
    
    successful_tests = sum(1 for _, success in results if success)
    total_tests = len(results)
    
    print(f"\nTests réussis: {successful_tests}/{total_tests}")
    
    if successful_tests == total_tests:
        print("\n🎉 Tous les tests sont passés ! L'application devrait fonctionner.")
        print("\n💡 Pour démarrer le serveur:")
        print("   uvicorn main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print(f"\n⚠️  {total_tests - successful_tests} test(s) ont échoué.")
        print("   Veuillez corriger les problèmes avant de démarrer le serveur.")

if __name__ == "__main__":
    main() 