from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import documents
from routers import salary_simple
from routers import coaching

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ou ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes de base (sans RAG)
app.include_router(documents.router, prefix="/api/documents")
app.include_router(salary_simple.router, prefix="/api/salary")
app.include_router(coaching.router, prefix="/api/coaching")

@app.get("/")
async def root():
    return {"message": "CareerFinance AI API - Version Simple"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "simple"} 