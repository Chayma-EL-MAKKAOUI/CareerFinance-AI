from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import json
from services.enhanced_salary_service import enhanced_salary_service
from services.rag_service import linkedin_rag

router = APIRouter()

class Recommendation(BaseModel):
    title: str
    description: str
    priority: str  # 'high', 'medium', 'low'

class Trend(BaseModel):
    title: str
    detail: str

class Step(BaseModel):
    numero: int
    contenu: str

class SalaryRequest(BaseModel):
    jobTitle: str
    location: str
    experienceYears: int
    currentSalary: int
    useLinkedInData: Optional[bool] = True

class SalaryBenchmarkRequest(BaseModel):
    jobTitle: str
    location: str
    experienceYears: int

class SalaryResponse(BaseModel):
    moyenne: int
    ecart: int
    ecart_pourcent: float
    minimum: int
    maximum: int
    percentile: int
    recommandations: List[Recommendation]
    tendances: List[Trend]
    salaireActuel: int
    jobTitle: str
    location: str
    experienceYears: int
    etapes: List[Step]
    linkedinInsights: Optional[dict] = None
    dataQuality: Optional[dict] = None

@router.get("/")
async def salary_enhanced_documentation():
    """Documentation du système d'analyse salariale enrichi"""
    return {
        "title": "Système d'Analyse Salariale Enrichi avec LinkedIn",
        "description": "API pour l'analyse salariale utilisant les données LinkedIn",
        "version": "1.0.0",
        "endpoints": {
            "POST /api/salary-enhanced/analyze": "Analyse salariale enrichie avec données LinkedIn",
            "POST /api/salary-enhanced/benchmarks": "Recherche de benchmarks salariaux",
            "GET /api/salary-enhanced/insights/{job_title}": "Insights salariaux pour un poste"
        },
        "features": [
            "Analyse basée sur des profils LinkedIn réels",
            "Estimation salariale avec niveau de confiance",
            "Compétences demandées par le marché",
            "Entreprises qui recrutent",
            "Titres de poste similaires",
            "Secteurs connexes"
        ]
    }

@router.post("/analyze", response_model=SalaryResponse)
async def analyze_salary_enhanced(data: SalaryRequest):
    """Analyse salariale enrichie avec données LinkedIn"""
    try:
        if data.useLinkedInData:
            # Vérifier si le système RAG est initialisé
            if not linkedin_rag.profiles or not linkedin_rag.index:
                raise HTTPException(
                    status_code=503,
                    detail="Système RAG non initialisé. Utilisez /api/rag/initialize d'abord."
                )
            
            # Utiliser le service enrichi avec LinkedIn
            response = enhanced_salary_service.generate_enhanced_salary_analysis(
                data.jobTitle, data.location, data.experienceYears, data.currentSalary
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="Cette API nécessite l'utilisation des données LinkedIn. Utilisez /api/salary/analyze pour l'analyse classique."
            )
        
        # Ajouter les métadonnées de la requête
        enriched_response = {
            **response,
            "salaireActuel": data.currentSalary,
            "jobTitle": data.jobTitle,
            "location": data.location,
            "experienceYears": data.experienceYears
        }
        
        return enriched_response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse salariale enrichie: {str(e)}")

@router.post("/benchmarks")
async def get_salary_benchmarks(data: SalaryBenchmarkRequest):
    """Recherche des benchmarks salariaux basés sur LinkedIn"""
    try:
        if not linkedin_rag.profiles or not linkedin_rag.index:
            raise HTTPException(
                status_code=503,
                detail="Système RAG non initialisé. Utilisez /api/rag/initialize d'abord."
            )
        
        benchmarks = enhanced_salary_service.search_salary_benchmarks(
            data.jobTitle, data.location, data.experienceYears
        )
        
        return {
            "jobTitle": data.jobTitle,
            "location": data.location,
            "experienceYears": data.experienceYears,
            "benchmarks": benchmarks['benchmarks'],
            "salaryEstimates": benchmarks['salary_estimates'],
            "totalProfiles": benchmarks['total_profiles']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la recherche de benchmarks: {str(e)}")

@router.get("/insights/{job_title}")
async def get_salary_insights(job_title: str, location: str = "Maroc", experience_years: int = 3):
    """Obtient des insights salariaux pour un poste donné"""
    try:
        if not linkedin_rag.profiles or not linkedin_rag.index:
            raise HTTPException(
                status_code=503,
                detail="Système RAG non initialisé. Utilisez /api/rag/initialize d'abord."
            )
        
        # Obtenir les insights LinkedIn
        insights = linkedin_rag.get_salary_insights(job_title, location, experience_years)
        
        # Estimer les salaires
        estimates = enhanced_salary_service._estimate_salaries_from_profiles(
            insights['profiles_similaires'], job_title, experience_years
        )
        
        return {
            "jobTitle": job_title,
            "location": location,
            "experienceYears": experience_years,
            "profilesAnalyzed": insights['total_profiles'],
            "salaryEstimates": estimates,
            "topSkills": [skill['skill'] for skill in insights.get('competences_demandees', [])[:10]],
            "topCompanies": [company['company'] for company in insights.get('entreprises_qui_recrutent', [])[:10]],
            "similarTitles": [title['title'] for title in insights.get('titres_similaires', [])[:10]],
            "alternativeLocations": [loc['location'] for loc in insights.get('localisations_alternatives', [])[:5]],
            "relatedSectors": [sector['sector'] for sector in insights.get('secteurs_connexes', [])[:5]]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'obtention des insights: {str(e)}")

@router.get("/status")
async def get_salary_rag_status():
    """Vérifie le statut du système RAG pour l'analyse salariale"""
    try:
        is_initialized = bool(linkedin_rag.profiles and linkedin_rag.index)
        profiles_count = len(linkedin_rag.profiles) if linkedin_rag.profiles else 0
        
        return {
            "isInitialized": is_initialized,
            "profilesCount": profiles_count,
            "indexExists": linkedin_rag.index is not None,
            "message": "Système RAG prêt pour l'analyse salariale" if is_initialized else "Système RAG non initialisé",
            "features": {
                "salaryEstimation": is_initialized,
                "benchmarkSearch": is_initialized,
                "skillsAnalysis": is_initialized,
                "companyInsights": is_initialized
            }
        }
        
    except Exception as e:
        return {
            "isInitialized": False,
            "profilesCount": 0,
            "indexExists": False,
            "message": f"Erreur lors de la vérification du statut: {str(e)}",
            "features": {
                "salaryEstimation": False,
                "benchmarkSearch": False,
                "skillsAnalysis": False,
                "companyInsights": False
            }
        }
