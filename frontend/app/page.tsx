'use client'

import { useState, useRef } from 'react'
import { useAuth } from '../lib/useAuth'
import { useRouter } from 'next/navigation'
import BulletinAnalysisResult from '../components/Results/BulletinAnalysisResult'
import type { BulletinData } from '../components/Results/BulletinAnalysisResult'
import SalaryAnalysisResult from '../components/Results/SalaryAnalysisResult'
import CareerCoachingResult from '../components/Results/CareerCoachingResult'
import { ragService } from '../lib/api'

export default function Home() {
const [careerUploading, setCareerUploading] = useState(false)
const [careerStatusMessage, setCareerStatusMessage] = useState('')
const [careerData, setCareerData] = useState(null)
const [uploading, setUploading] = useState(false)
const [statusMessage, setStatusMessage] = useState('')
const fileInputRef = useRef<HTMLInputElement>(null)
const [resultData, setResultData] = useState<any>(null)

  const [activeTab, setActiveTab] = useState('bulletin-paie')
  const { login, isLoggedIn, isLoading } = useAuth()
  const router = useRouter()

  // États pour les résultats
  const [showBulletinResult, setShowBulletinResult] = useState(false)
  const [showSalaryResult, setShowSalaryResult] = useState(false)
  const [showCareerResult, setShowCareerResult] = useState(false)

  // États pour le RAG
  const useLinkedInData = true // Toujours activé par défaut
  const [ragStatus, setRagStatus] = useState<any>(null)

  // États pour les données des formulaires
 
const [bulletinData, setBulletinData] = useState<BulletinData>({
  fileName: '',
  resume: {
    salaireBrut: 0,
    salaireNet: 0,
    cotisations: 0,
    impots: 0,
  },
  details: {
    salaireBase: 0,
    primes: [], 
    heuresSupp: [], 
    cotisations: [], 
    impots: [], 
    netAPayer: 0,
  },
  anomalies: [],
  recommandations: []
})

  const [salaryFormData, setSalaryFormData] = useState({
    poste: '',
    experience: '',
    localisation: '',
    salaireActuel: 0
  })

  const [careerFormData, setCareerFormData] = useState({
    objectif: '',
    competences: '',
    secteur: ''
  })



  const clearField = (field: string) => {
    setCareerFormData({...careerFormData, [field]: ''})
  }

  const handleQuickLogin = () => {
    login({
      name: 'Demo User',
      email: 'demo@example.com',
      isLoggedIn: true
    })
    router.push('/dashboard')
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
  const file = e.target.files?.[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)

  setUploading(true)
  setStatusMessage('Analyse en cours...')

  try {
    const response = await fetch('http://localhost:8000/api/documents/upload', {
      method: 'POST',
      body: formData
    })

    if (!response.ok) throw new Error('Erreur serveur')

    const data = await response.json()
    console.log("📦 Données reçues de l'API :", data)
    setResultData(data)
    setStatusMessage('Analyse terminée ✅')
    // ⬇️ Ici on met à jour bulletinData à partir des vraies données API
setBulletinData({
  fileName: data.fileName || 'Document analysé',
  resume: {
    salaireBrut: data.resume?.salaireBrut || 0,
    salaireNet: data.resume?.salaireNet || 0,
    cotisations: data.resume?.cotisations || 0,
    impots: data.resume?.impots || 0,
  },
  details: {
    salaireBase: data.details?.salaireBase || 0,
    primes: data.details?.primes || [],

    heuresSupp: data.details?.heuresSupp || [],
    cotisations: data.details?.cotisations || [],
    impots: data.details?.impots || [],

    netAPayer: data.details?.netAPayer || 0
  },
  anomalies: data.anomalies || [],
  recommandations: data.recommandations || []
})



// Et on affiche le composant stylisé
setShowBulletinResult(true)
  } catch (err: any) {
    setStatusMessage('Erreur : ' + err.message)
  } finally {
    setUploading(false)
  }
}


  // Fonctions de gestion des soumissions
  const handleBulletinAnalysis = () => {
    // Simulation de données d'analyse de bulletin
    
   
const mockBulletinData = {
  fileName: 'bulletin_juillet_2025.pdf',
  resume: {
    salaireBrut: 25000,
    salaireNet: 18500,
    cotisations: 4500,
    impots: 2000
  },
  details: {
  salaireBase: 20000,
  primes: [
    { libelle: "Congés payés", montant: 1000 },
    { libelle: "Prime de rendement", montant: 2000 }
  ],
  heuresSupp: [
    { libelle: "Heures nuit", montant: 1500 }
  ],
  cotisations: [
    { libelle: "CNSS", montant: 1500, type: "patronale" },
    { libelle: "AMO", montant: 1200, type: "patronale" },
    { libelle: "Retraite Complémentaire", montant: 1000, type: "salariale" },
    { libelle: "Assurance Chômage", montant: 800, type: "salariale" }
  ],
  impots: [
    { libelle: "IR", montant: 2000 }
  ],
  netAPayer: 18500
}
,
  anomalies: [
    {
      type: 'Cotisation',
      title: 'Cotisation excessive',
      description: 'La cotisation retraite semble plus élevée que la moyenne.',
      impact: 'Réduit le salaire net.'
    }
  ],
  recommandations: [
    'Vérifiez votre taux de cotisation avec l’URSSAF.',
    'Discutez avec votre employeur des options d’optimisation fiscale.'
  ]
}


    setBulletinData(mockBulletinData)
    setShowBulletinResult(true)
  }

  const handleSalaryAnalysis = async () => {
    try {
      const payload = {
        jobTitle: salaryFormData.poste,
        location: salaryFormData.localisation,
        experienceYears: parseInt(salaryFormData.experience),
        currentSalary: salaryFormData.salaireActuel,
        useLinkedInData: useLinkedInData
      }

      console.log("📤 Payload envoyé:", payload)

      let data;

      if (useLinkedInData) {
        // Vérifier d'abord le statut du RAG
        try {
          const statusResponse = await fetch("http://localhost:8000/api/salary-enhanced/status")
          const status = await statusResponse.json()

          if (status.isInitialized) {
            // Utiliser le service enrichi
            const response = await fetch("http://localhost:8000/api/salary-enhanced/analyze", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload)
            })
            data = await response.json()
            console.log("📦 Analyse enrichie avec LinkedIn :", data)
            console.log("💰 Salaire reçu dans la réponse:", data.salaireActuel)
          } else {
            // Fallback vers l'analyse classique
            console.log("⚠️ RAG non initialisé, utilisation de l'analyse classique")
            const response = await fetch("http://localhost:8000/api/salary/analyze", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload)
            })
            data = await response.json()
            console.log("📦 Analyse classique (fallback):", data)
            console.log("💰 Salaire reçu dans la réponse:", data.salaireActuel)
          }
        } catch (ragError) {
          // Si le service enrichi n'est pas disponible, utiliser l'analyse classique
          console.log("⚠️ Service enrichi non disponible, utilisation de l'analyse classique")
          const response = await fetch("http://localhost:8000/api/salary/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
          })
          data = await response.json()
          console.log("📦 Analyse classique (erreur RAG):", data)
          console.log("💰 Salaire reçu dans la réponse:", data.salaireActuel)
        }
      } else {
        // Utiliser l'analyse classique
        const response = await fetch("http://localhost:8000/api/salary/analyze", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        })
        data = await response.json()
        console.log("📦 Analyse classique:", data)
        console.log("💰 Salaire reçu dans la réponse:", data.salaireActuel)
      }

      setResultData(data)
      setShowSalaryResult(true)

    } catch (err: any) {
      console.error("Erreur analyse salariale :", err.message)
    }
  }

  const handleCareerCoaching = async () => {
  setCareerUploading(true)
  setCareerStatusMessage("🔍 Vérification du système LinkedIn...")

  try {
    // D'abord, vérifier le statut du système RAG LinkedIn
    let endpoint = "http://localhost:8000/api/coaching/coaching" // Fallback classique
    let useLinkedInData = false
    let ragProfilesCount = 0

    try {
      const ragStatusResponse = await fetch("http://localhost:8000/api/rag/status")
      if (ragStatusResponse.ok) {
        const ragStatus = await ragStatusResponse.json()

        // Si le RAG est disponible, utiliser l'endpoint enrichi
        if (ragStatus.isInitialized && ragStatus.profilesCount > 0) {
          endpoint = "http://localhost:8000/api/rag/enhanced-coaching"
          useLinkedInData = true
          ragProfilesCount = ragStatus.profilesCount
          setCareerStatusMessage(`✨ Analyse enrichie avec ${ragStatus.profilesCount} profils LinkedIn...`)
        } else {
          setCareerStatusMessage("📊 Analyse classique (RAG LinkedIn en cours d'initialisation)...")
        }
      } else {
        setCareerStatusMessage("📊 Analyse classique (RAG LinkedIn non disponible)...")
      }
    } catch (ragError) {
      console.log("RAG non disponible, utilisation du coaching classique")
      setCareerStatusMessage("📊 Analyse classique...")
    }

    const requestBody = {
      goal: careerFormData.objectif || 'Évoluer vers un poste de management',
      skills: careerFormData.competences
        ? careerFormData.competences.split(',').map((c) => c.trim())
        : ['JavaScript', 'React', 'Node.js'],
      sector: careerFormData.secteur || 'Technologie',
      ...(useLinkedInData && { useLinkedInData: true })
    }

    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(requestBody),
    });

    const result = await response.json();

    if (!response.ok) {
      console.error("Erreur :", result.detail);
      setCareerStatusMessage("Erreur : " + result.detail)
      return;
    }

    // Stocker le résultat retourné dans un état pour l'affichage
    console.log("✅ Données retournées :", result);
    setCareerData(result);
    setShowCareerResult(true);

    if (useLinkedInData) {
      setCareerStatusMessage(`🎉 Analyse terminée avec insights LinkedIn (${ragProfilesCount} profils analysés) !`)
    } else {
      setCareerStatusMessage("✅ Analyse terminée !")
    }
  } catch (error) {
    console.error("❌ Erreur fetch coaching :", error);
     setCareerStatusMessage("Erreur : " + (error as Error).message)
  }
  finally {
    setCareerUploading(false)
  }
};


  const tabs = [
    { id: 'bulletin-paie', label: 'Bulletin de Paie / contrat' },
    { id: 'analyse-salariale', label: 'Analyse Salariale' },
    { id: 'coaching-carriere', label: 'Coaching Carrière' }
  ]

 
  const renderTabContent = () => {
    switch (activeTab) {
      case 'bulletin-paie':
        return (
    <div className="space-y-6">
      <div
        className="relative border-2 border-dashed border-blue-300 rounded-xl p-6 text-center bg-gradient-to-br from-blue-50 to-indigo-50 hover:border-blue-400 transition-all duration-300 group cursor-pointer"
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          type="file"
          accept=".pdf,.jpg,.png"
          ref={fileInputRef}
          onChange={handleFileChange}
          className="hidden"
        />
        <div className="relative">
          <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mx-auto mb-3">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          <div className="text-blue-600 text-lg font-semibold mb-2">
            Déposez votre bulletin de paie ou contrat ici
          </div>
          <div className="text-gray-500 text-sm">
            Formats acceptés : PDF, JPG, PNG • Taille max : 10MB
          </div>
        </div>
      </div>

      <button
        onClick={() => fileInputRef.current?.click()}
        disabled={uploading}
        className="w-full bg-gradient-to-r from-purple-500 to-cyan-400 text-white py-3 rounded-xl font-semibold hover:shadow-xl hover:scale-105 transition-all duration-300"
      >
        {uploading ? 'Analyse en cours...' : 'Analyser mon bulletin ou contrat'}
      </button>

      {statusMessage && <div className="text-center text-sm text-gray-600">{statusMessage}</div>}

      {resultData && null}

    </div>
  )

      case 'analyse-salariale':
        return (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                  <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                  <span>Intitulé du poste</span>
                </label>
                <input
                  type="text"
                  placeholder="Ex : Développeur Full-Stack"
                  value={salaryFormData.poste}
                  onChange={(e) => setSalaryFormData({...salaryFormData, poste: e.target.value})}
                  className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                  <div className="w-2 h-2 bg-cyan-400 rounded-full"></div>
                  <span>Années d'expérience</span>
                </label>
                <select
                  value={salaryFormData.experience}
                  onChange={(e) => setSalaryFormData({...salaryFormData, experience: e.target.value})}
                  className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white"
                >
                  <option>Sélectionnez</option>
                  <option>0-2 ans</option>
                  <option>3-5 ans</option>
                  <option>5-10 ans</option>
                  <option>10+ ans</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                  <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                  <span>Localisation</span>
                </label>
                <input
                  type="text"
                  placeholder="Ex : Casa, Rabat, Tanger..."
                  value={salaryFormData.localisation}
                  onChange={(e) => setSalaryFormData({...salaryFormData, localisation: e.target.value})}
                  className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                  <div className="w-2 h-2 bg-cyan-400 rounded-full"></div>
                  <span>Salaire actuel (MAD/mois)</span>
                </label>
                <input
                  type="number"
                  placeholder="Ex : 15 000"
                  value={salaryFormData.salaireActuel || ''}
                  onChange={(e) => setSalaryFormData({...salaryFormData, salaireActuel: parseInt(e.target.value) || 0})}
                  className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
                />
              </div>
            </div>



            <button
              onClick={handleSalaryAnalysis}
              className="w-full bg-gradient-to-r from-purple-500 to-cyan-400 text-white py-3 rounded-xl font-semibold hover:shadow-xl hover:shadow-purple-500/25 hover:scale-105 transition-all duration-300 transform"
            >
              <span className="flex items-center justify-center space-x-3">
                <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
                <span>Analyser mon positionnement</span>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              </span>
            </button>
          </div>
        )

      case 'coaching-carriere':
        return (
          <div className="space-y-6">

            <div className="space-y-2">
              <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                <span>Objectif professionnel</span>
              </label>
              <textarea
                placeholder="Décrivez votre objectif de carrière..."
                rows={3}
                value={careerFormData.objectif}
                onChange={(e) => setCareerFormData({...careerFormData, objectif: e.target.value})}
                className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md resize-none text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
              />
            </div>
            <div className="space-y-2">
              <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                <div className="w-2 h-2 bg-cyan-400 rounded-full"></div>
                <span>Compétences clés</span>
              </label>
              <input
                type="text"
                placeholder="Ex : JavaScript, Python, React..."
                value={careerFormData.competences}
                onChange={(e) => setCareerFormData({...careerFormData, competences: e.target.value})}
                className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
              />
            </div>
            <div className="space-y-2">
              <label className="block text-gray-700 dark:text-gray-300 font-semibold mb-2 flex items-center space-x-2">
                <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                <span>Secteur d'activité</span>
              </label>
              <select
                value={careerFormData.secteur}
                onChange={(e) => setCareerFormData({...careerFormData, secteur: e.target.value})}
                className="w-full p-3 border border-gray-200 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white/70 dark:bg-gray-700/70 backdrop-blur-sm transition-all duration-200 hover:shadow-md text-gray-900 dark:text-white"
              >
                <option>Sélectionnez...</option>
                <option>Technologie</option>
                <option>Finance</option>
                <option>Santé</option>
                <option>Éducation</option>
                <option>Commerce</option>
              </select>
            </div>



            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
             <button
               onClick={handleCareerCoaching}
               disabled={careerUploading}
               className="bg-gradient-to-r from-purple-500 to-cyan-400 text-white py-3 rounded-xl font-semibold hover:shadow-xl hover:shadow-purple-500/25 hover:scale-105 transition-all duration-300 transform"
                                              >
                <span className="flex items-center justify-center space-x-2">
                 {careerUploading && <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>}
                <span>{careerUploading ? 'Analyse en cours...' : 'Générer mon plan de carrière'}</span>
               </span>
              </button>


              <button
                onClick={handleCareerCoaching}
                className="bg-gradient-to-r from-blue-500 to-pink-500 text-white py-3 rounded-xl font-semibold hover:shadow-xl hover:shadow-blue-500/25 hover:scale-105 transition-all duration-300 transform"
              >
                <span className="flex items-center justify-center space-x-2">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                  <span>Script de négociation</span>
                </span>
              </button>
                {careerStatusMessage && (
                <div className="text-center text-sm text-gray-600 mt-2">{careerStatusMessage}</div>
              )}
            </div>
          </div>
        )

      default:
        return null
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 pt-6 pb-6 px-6 transition-colors duration-300">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-r from-purple-500 to-cyan-400 rounded-2xl mb-6 shadow-lg animate-float animate-glow">
            <span className="text-white font-bold text-2xl">CF</span>
          </div>
          <h1 className="text-5xl font-bold bg-gradient-to-r from-gray-900 via-purple-900 to-gray-900 dark:from-white dark:via-purple-300 dark:to-white bg-clip-text text-transparent mb-4">
            CareerFinance AI
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto leading-relaxed">
            Votre assistant intelligent pour optimiser votre carrière et comprendre vos finances
          </p>
          <div className="mt-6 flex flex-col items-center space-y-4">
            <div className="flex space-x-2">
              <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse"></div>
              <div className="w-2 h-2 bg-cyan-400 rounded-full animate-pulse delay-75"></div>
              <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse delay-150"></div>
            </div>
            {!isLoading && !isLoggedIn && (
              <button
                onClick={handleQuickLogin}
                className="bg-gradient-to-r from-green-500 to-emerald-500 text-white px-6 py-2 rounded-xl text-sm font-medium hover:shadow-xl hover:shadow-green-500/25 hover:scale-105 transition-all duration-300"
              >
                🚀 Connexion rapide (Demo)
              </button>
            )}
          </div>
        </div>

        <div className="max-w-4xl mx-auto">
          {/* Main Content */}
          <div>
            {/* Navigation Tabs */}
            <div className="flex space-x-2 mb-6 bg-white/70 dark:bg-gray-800/70 backdrop-blur-sm p-2 rounded-xl shadow-lg border border-white/20 dark:border-gray-700/20">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex-1 py-4 px-6 rounded-xl font-medium transition-all duration-300 transform hover:scale-105 ${
                    activeTab === tab.id
                      ? 'bg-gradient-to-r from-purple-500 to-cyan-400 text-white shadow-xl shadow-purple-500/25'
                      : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-white/50 dark:hover:bg-gray-700/50'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm rounded-xl p-6 shadow-xl border border-white/20 dark:border-gray-700/20">
              {renderTabContent()}
            </div>
          </div>
        </div>
      </div>

      {/* Composants de résultats */}
      {showBulletinResult && (
        <BulletinAnalysisResult
          data={bulletinData}
          onClose={() => setShowBulletinResult(false)}
        />
      )}

      {showSalaryResult && resultData && (
  <SalaryAnalysisResult
    data={resultData}
    onClose={() => setShowSalaryResult(false)}
  />
)}


      {showCareerResult && careerData && (
  <CareerCoachingResult
    data={careerData}
    onClose={() => setShowCareerResult(false)}
  />
)}

    </div>
  )
}