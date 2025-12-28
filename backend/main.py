"""
MockMatch Backend - FastAPI Main Application
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.routers import upload, interview
from backend.schemas import HealthResponse
from config import OLLAMA_MODEL, OLLAMA_BASE_URL, VECTOR_DB_DIR

# Global state
app_state = {
    "rag_ready": False,
    "ollama_ready": False,
    "document_count": 0
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    print("🚀 MockMatch Backend başlatılıyor...")
    
    # Check Ollama connection
    try:
        import requests
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": "test", "stream": False},
            timeout=10
        )
        if response.status_code == 200:
            app_state["ollama_ready"] = True
            print(f"✅ Ollama bağlantısı başarılı ({OLLAMA_MODEL})")
    except Exception as e:
        print(f"⚠️ Ollama bağlantısı kurulamadı: {e}")
        print("💡 Ollama'yı başlatın: ollama serve")
    
    # Check RAG database
    try:
        if VECTOR_DB_DIR.exists() and any(VECTOR_DB_DIR.iterdir()):
            app_state["rag_ready"] = True
            # Count documents
            metadata_path = VECTOR_DB_DIR / "metadata.pkl"
            if metadata_path.exists():
                import pickle
                with open(metadata_path, 'rb') as f:
                    docs = pickle.load(f)
                    app_state["document_count"] = len(docs)
            print(f"✅ RAG veritabanı yüklendi ({app_state['document_count']} kayıt)")
        else:
            print("⚠️ RAG veritabanı bulunamadı")
            print("💡 Oluşturmak için: python -c \"from src.rag_engine import create_knowledge_base; create_knowledge_base()\"")
    except Exception as e:
        print(f"⚠️ RAG durumu kontrol edilemedi: {e}")
    
    print("✅ Backend hazır!")
    print(f"📡 API: http://localhost:8000")
    print(f"📚 Docs: http://localhost:8000/docs")
    
    yield
    
    print("👋 Backend kapatılıyor...")


# Create FastAPI app
app = FastAPI(
    title="MockMatch API",
    description="AI-Powered Technical Interview Simulator API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Frontend erişimi için
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # React default
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(interview.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "name": "MockMatch API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Sistem durumu kontrolü."""
    return HealthResponse(
        status="healthy" if app_state["ollama_ready"] else "degraded",
        rag_ready=app_state["rag_ready"],
        ollama_ready=app_state["ollama_ready"],
        model_name=OLLAMA_MODEL,
        document_count=app_state["document_count"]
    )


@app.post("/api/rebuild-rag", tags=["Admin"])
async def rebuild_rag():
    """RAG veritabanını yeniden oluştur."""
    try:
        from src.rag_engine import create_knowledge_base
        success = create_knowledge_base()
        
        if success:
            app_state["rag_ready"] = True
            # Recount documents
            metadata_path = VECTOR_DB_DIR / "metadata.pkl"
            if metadata_path.exists():
                import pickle
                with open(metadata_path, 'rb') as f:
                    docs = pickle.load(f)
                    app_state["document_count"] = len(docs)
            
            return {"success": True, "message": "RAG veritabanı oluşturuldu", "document_count": app_state["document_count"]}
        else:
            return {"success": False, "message": "Doküman bulunamadı"}
    except Exception as e:
        return {"success": False, "message": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
