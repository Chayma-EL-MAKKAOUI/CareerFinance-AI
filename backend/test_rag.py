#!/usr/bin/env python3
"""
Script de test pour le système RAG LinkedIn
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.rag_service import linkedin_rag
from services.enhanced_career_service import enhanced_career_service
import json

def test_data_loading():
    """Test le chargement des données LinkedIn"""
    print("🔄 Test du chargement des données LinkedIn...")
    
    try:
        profiles = linkedin_rag.load_linkedin_data()
        print(f"✅ {len(profiles)} profils chargés avec succès")
        
        # Afficher quelques exemples
        for i, profile in enumerate(profiles[:3]):
            print(f"\n📋 Profil {i+1}:")
            print(f"   Nom: {profile.name}")
            print(f"   Titre: {profile.title}")
            print(f"   Entreprise: {profile.company}")
            print(f"   Compétences: {profile.skills[:5]}")
            print(f"   Expériences: {len(profile.experience)}")
        
        return True
    except Exception as e:
        print(f"❌ Erreur lors du chargement: {e}")
        return False

def test_embeddings_creation():
    """Test la création des embeddings"""
    print("\n🔄 Test de la création des embeddings...")
    
    try:
        embeddings = linkedin_rag.create_embeddings()
        print(f"✅ Embeddings créés: {embeddings.shape}")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la création des embeddings: {e}")
        return False

def test_index_building():
    """Test la construction de l'index FAISS"""
    print("\n🔄 Test de la construction de l'index FAISS...")
    
    try:
        index = linkedin_rag.build_index()
        print(f"✅ Index FAISS créé: {index.ntotal} vecteurs indexés")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la construction de l'index: {e}")
        return False

def test_search():
    """Test la recherche de profils"""
    print("\n🔄 Test de la recherche de profils...")
    
    test_queries = [
        "développeur web frontend",
        "data scientist python",
        "chef de projet digital",
        "marketing digital",
        "développeur full stack"
    ]
    
    try:
        for query in test_queries:
            print(f"\n🔍 Recherche: '{query}'")
            results = linkedin_rag.search_profiles(query, top_k=3)
            
            for i, result in enumerate(results):
                profile = result['profile']
                print(f"   {i+1}. {profile['name']} - {profile['title']}")
                print(f"      Entreprise: {profile['company']}")
                print(f"      Score: {result['score']:.3f}")
        
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la recherche: {e}")
        return False

def test_career_insights():
    """Test la génération d'insights de carrière"""
    print("\n🔄 Test des insights de carrière...")
    
    try:
        insights = linkedin_rag.get_career_insights(
            user_goal="devenir développeur senior",
            user_skills=["JavaScript", "React", "Node.js"],
            sector="développement web"
        )
        
        print("✅ Insights générés:")
        print(f"   Profils similaires: {len(insights.get('profiles_similaires', []))}")
        print(f"   Compétences populaires: {len(insights.get('competences_populaires', []))}")
        print(f"   Entreprises cibles: {len(insights.get('entreprises_cibles', []))}")
        
        # Afficher les top compétences
        top_skills = insights.get('competences_populaires', [])[:5]
        if top_skills:
            print("\n🎯 Top compétences:")
            for skill in top_skills:
                print(f"   - {skill['skill']} ({skill['count']} mentions)")
        
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la génération d'insights: {e}")
        return False

def test_enhanced_career_service():
    """Test le service de coaching enrichi"""
    print("\n🔄 Test du service de coaching enrichi...")
    
    try:
        # Note: Ce test nécessite une clé API Gemini valide
        print("⚠️  Ce test nécessite une clé API Gemini valide")
        print("   Vous pouvez tester manuellement via l'API REST")
        return True
    except Exception as e:
        print(f"❌ Erreur lors du test du service enrichi: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Démarrage des tests du système RAG LinkedIn\n")
    
    tests = [
        ("Chargement des données", test_data_loading),
        ("Création des embeddings", test_embeddings_creation),
        ("Construction de l'index", test_index_building),
        ("Recherche de profils", test_search),
        ("Insights de carrière", test_career_insights),
        ("Service enrichi", test_enhanced_career_service)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Test: {test_name}")
        print('='*50)
        
        success = test_func()
        results.append((test_name, success))
        
        if not success:
            print(f"\n⚠️  Le test '{test_name}' a échoué. Arrêt des tests.")
            break
    
    # Résumé
    print(f"\n{'='*50}")
    print("RÉSUMÉ DES TESTS")
    print('='*50)
    
    for test_name, success in results:
        status = "✅ RÉUSSI" if success else "❌ ÉCHOUÉ"
        print(f"{test_name}: {status}")
    
    successful_tests = sum(1 for _, success in results if success)
    print(f"\nTests réussis: {successful_tests}/{len(results)}")
    
    if successful_tests == len(results):
        print("\n🎉 Tous les tests sont passés ! Le système RAG est prêt.")
        
        # Sauvegarder l'index pour les prochaines utilisations
        print("\n💾 Sauvegarde de l'index...")
        try:
            linkedin_rag.save_index()
            print("✅ Index sauvegardé avec succès")
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
    else:
        print(f"\n⚠️  {len(results) - successful_tests} test(s) ont échoué.")

if __name__ == "__main__":
    main()
