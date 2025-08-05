#!/usr/bin/env python3
"""
Script de test pour l'analyse salariale enrichie avec RAG LinkedIn
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.rag_service import linkedin_rag
from services.enhanced_salary_service import enhanced_salary_service
import json

def test_rag_initialization():
    """Test l'initialisation du système RAG"""
    print("🔍 Test d'initialisation du RAG...")
    
    try:
        # Charger les données LinkedIn
        profiles = linkedin_rag.load_linkedin_data()
        print(f"✅ {len(profiles)} profils LinkedIn chargés")
        
        # Construire l'index
        if not linkedin_rag.index:
            print("📊 Construction de l'index FAISS...")
            linkedin_rag.build_index()
            print("✅ Index FAISS construit")
        else:
            print("✅ Index FAISS déjà disponible")
            
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        return False

def test_salary_insights():
    """Test la génération d'insights salariaux"""
    print("\n🔍 Test des insights salariaux...")
    
    try:
        # Test avec différents postes
        test_cases = [
            {"job_title": "Développeur", "location": "Casablanca", "experience": 3},
            {"job_title": "Manager", "location": "Rabat", "experience": 5},
            {"job_title": "Ingénieur", "location": "Maroc", "experience": 2}
        ]
        
        for case in test_cases:
            print(f"\n📋 Test: {case['job_title']} - {case['location']} - {case['experience']} ans")
            
            insights = linkedin_rag.get_salary_insights(
                case['job_title'], case['location'], case['experience']
            )
            
            print(f"   📊 {insights['total_profiles']} profils similaires trouvés")
            print(f"   🎯 {len(insights.get('competences_demandees', []))} compétences identifiées")
            print(f"   🏢 {len(insights.get('entreprises_qui_recrutent', []))} entreprises trouvées")
            
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test des insights: {e}")
        return False

def test_enhanced_salary_analysis():
    """Test l'analyse salariale enrichie complète"""
    print("\n🔍 Test de l'analyse salariale enrichie...")
    
    try:
        # Cas de test
        job_title = "Développeur Full Stack"
        location = "Casablanca"
        experience_years = 3
        current_salary = 15000
        
        print(f"📋 Analyse pour: {job_title} - {location} - {experience_years} ans - {current_salary} MAD")
        
        # Générer l'analyse enrichie
        analysis = enhanced_salary_service.generate_enhanced_salary_analysis(
            job_title, location, experience_years, current_salary
        )
        
        print("✅ Analyse générée avec succès!")
        print(f"   💰 Salaire moyen estimé: {analysis.get('moyenne', 'N/A')} MAD")
        print(f"   📈 Écart: {analysis.get('ecart', 'N/A')} MAD")
        print(f"   🎯 Recommandations: {len(analysis.get('recommandations', []))}")
        print(f"   📊 Insights LinkedIn: {'Oui' if analysis.get('linkedinInsights') else 'Non'}")
        
        if analysis.get('linkedinInsights'):
            insights = analysis['linkedinInsights']
            print(f"   👥 Profils analysés: {insights.get('profilesAnalyzed', 0)}")
            print(f"   🎯 Niveau de confiance: {insights.get('confidenceLevel', 0):.1%}")
            print(f"   💼 Compétences clés: {', '.join(insights.get('topSkills', [])[:3])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse enrichie: {e}")
        return False

def test_benchmarks():
    """Test la recherche de benchmarks"""
    print("\n🔍 Test des benchmarks salariaux...")
    
    try:
        benchmarks = enhanced_salary_service.search_salary_benchmarks(
            "Développeur", "Casablanca", 3
        )
        
        print(f"✅ {benchmarks['total_profiles']} profils de benchmark trouvés")
        print(f"   💰 Estimation min: {benchmarks['salary_estimates']['estimated_min']} MAD")
        print(f"   💰 Estimation max: {benchmarks['salary_estimates']['estimated_max']} MAD")
        print(f"   💰 Estimation moyenne: {benchmarks['salary_estimates']['estimated_avg']} MAD")
        print(f"   🎯 Niveau de confiance: {benchmarks['salary_estimates']['confidence_level']:.1%}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test des benchmarks: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Test du système d'analyse salariale enrichie avec RAG LinkedIn")
    print("=" * 70)
    
    # Tests séquentiels
    tests = [
        ("Initialisation RAG", test_rag_initialization),
        ("Insights salariaux", test_salary_insights),
        ("Analyse enrichie", test_enhanced_salary_analysis),
        ("Benchmarks", test_benchmarks)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        success = test_func()
        results.append((test_name, success))
    
    # Résumé
    print(f"\n{'='*70}")
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 70)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASSÉ" if success else "❌ ÉCHOUÉ"
        print(f"{test_name:.<30} {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 Résultat global: {passed}/{len(results)} tests passés")
    
    if passed == len(results):
        print("🎉 Tous les tests sont passés! Le système RAG pour l'analyse salariale est opérationnel.")
    else:
        print("⚠️ Certains tests ont échoué. Vérifiez la configuration.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
