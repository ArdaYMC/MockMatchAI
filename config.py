"""
MockMatch Configuration
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
VECTOR_DB_DIR = BASE_DIR / "vector_db"
MODELS_DIR = BASE_DIR / "models"

# Ollama Settings
OLLAMA_MODEL = "interviewllama"  # Fine-tuned interview model
OLLAMA_BASE_URL = "http://localhost:11434"

# RAG Settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
TOP_K_RESULTS = 10  # Increased for re-ranking (retrieve more, then filter)

# ChromaDB
CHROMA_COLLECTION_NAME = "technical_docs"

# Interview Settings
MAX_QUESTIONS = 10
SCORE_SCALE = 10

# Interview Levels
INTERVIEW_LEVELS = {
    "junior": {
        "name": "Junior",
        "difficulty": "Kolay",
        "question_depth": "Temel kavramlar, basit kod örnekleri, syntax bilgisi",
        "expected_experience": "0-2 yıl",
        "score_threshold": 5,
        "description": "Temel teknik bilgi ve kavramsal anlayış test edilir."
    },
    "mid": {
        "name": "Mid-Level",
        "difficulty": "Orta",
        "question_depth": "Tasarım kararları, best practices, performans optimizasyonu",
        "expected_experience": "2-5 yıl",
        "score_threshold": 6,
        "description": "Pratik deneyim ve problem çözme becerileri değerlendirilir."
    },
    "senior": {
        "name": "Senior",
        "difficulty": "Zor",
        "question_depth": "Sistem tasarımı, trade-off analizi, mimari kararlar, liderlik",
        "expected_experience": "5+ yıl",
        "score_threshold": 7,
        "description": "Derin teknik bilgi, mimari düşünce ve liderlik becerileri sorgulanır."
    }
}
