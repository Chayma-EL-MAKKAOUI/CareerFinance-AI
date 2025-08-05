from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import documents
from routers import salary
from routers import salary_enhanced
from routers import coaching
from routers import rag_coaching


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ou ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(documents.router, prefix="/api/documents")
app.include_router(salary.router, prefix="/api/salary")
app.include_router(salary_enhanced.router, prefix="/api/salary-enhanced")
app.include_router(coaching.router, prefix="/api/coaching")
app.include_router(rag_coaching.router, prefix="/api/rag")


