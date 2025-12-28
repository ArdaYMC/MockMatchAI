"""
MockMatch Backend - CV Upload Router
"""
import io
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.cv_parser import CVParser
from backend.schemas import CVAnalysisResponse

router = APIRouter(prefix="/api", tags=["CV"])

# In-memory session storage (production'da Redis kullanılmalı)
cv_sessions: Dict[str, dict] = {}


def calculate_ats_score(skills: list, experience_level: str) -> int:
    """ATS uyumluluk puanı hesapla"""
    base_score = 60
    skill_bonus = min(len(skills) * 2, 25)  # Max 25 puan
    
    level_bonus = {
        "Junior": 5,
        "Mid-Level": 10,
        "Senior": 15
    }.get(experience_level, 5)
    
    return min(base_score + skill_bonus + level_bonus, 100)


def calculate_structure_score(cv_text: str, skills: list) -> int:
    """Yapısal bütünlük puanı hesapla"""
    base_score = 50
    
    # Anahtar kelime kontrolleri
    keywords = ["experience", "education", "skills", "deneyim", "eğitim", "beceri", "proje"]
    keyword_bonus = sum(3 for kw in keywords if kw.lower() in cv_text.lower())
    
    # Uzunluk bonusu
    length_bonus = min(len(cv_text) // 500, 15)
    
    # Skill sayısı bonusu
    skill_bonus = min(len(skills) * 2, 20)
    
    return min(base_score + keyword_bonus + length_bonus + skill_bonus, 100)


def generate_suggestion(skills: list, focus_areas: list) -> str:
    """Öneri oluştur"""
    suggestions = []
    
    # DevOps eksikliği
    devops_skills = {"docker", "kubernetes", "aws", "azure", "gcp", "ci/cd"}
    if not any(s.lower() in devops_skills for s in skills):
        suggestions.append("\"Docker\" ve \"CI/CD\" deneyimlerinizi eklemeniz puanınızı artırabilir")
    
    # Backend odaklı ama frontend eksik
    if "Backend" in focus_areas and "Frontend" not in focus_areas:
        suggestions.append("Frontend teknolojileri de eklemeniz full-stack pozisyonlar için avantaj sağlar")
    
    if not suggestions:
        suggestions.append("CV'niz iyi görünüyor, spesifik proje örnekleri ekleyebilirsiniz")
    
    return suggestions[0]


@router.post("/upload-cv", response_model=CVAnalysisResponse)
async def upload_cv(file: UploadFile = File(...)):
    """
    CV yükle ve analiz et.
    
    Returns:
        CVAnalysisResponse: Analiz sonuçları ve session_id
    """
    # Dosya tipi kontrolü
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Sadece PDF dosyaları kabul edilmektedir")
    
    # Dosya boyutu kontrolü (5MB)
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Dosya boyutu 5MB'ı geçemez")
    
    try:
        # CV parse
        parser = CVParser()
        pdf_stream = io.BytesIO(content)
        cv_text = parser.parse_pdf(pdf_stream)
        
        if not cv_text:
            raise HTTPException(status_code=400, detail="CV okunamadı")
        
        # Analiz
        summary = parser.get_cv_summary()
        skills = summary.get("skills", [])
        experience_level = summary.get("experience_level", "Mid-Level")
        focus_areas = summary.get("focus_areas", [])
        
        # Puanlar
        ats_score = calculate_ats_score(skills, experience_level)
        structure_score = calculate_structure_score(cv_text, skills)
        overall_score = int((ats_score * 0.6) + (structure_score * 0.4))
        
        # Session oluştur
        session_id = str(uuid.uuid4())
        cv_sessions[session_id] = {
            "cv_text": cv_text,
            "summary": summary,
            "parser": parser,
            "skills": skills,
            "experience_level": experience_level,
            "focus_areas": focus_areas
        }
        
        return CVAnalysisResponse(
            success=True,
            session_id=session_id,
            score=overall_score,
            ats_score=ats_score,
            structure_score=structure_score,
            experience_level=experience_level,
            skills=skills[:15],  # İlk 15 beceri
            focus_areas=focus_areas,
            skill_count=len(skills),
            suggestion=generate_suggestion(skills, focus_areas)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CV işlenirken hata: {str(e)}")


@router.get("/cv-session/{session_id}")
async def get_cv_session(session_id: str):
    """CV session bilgilerini getir"""
    if session_id not in cv_sessions:
        raise HTTPException(status_code=404, detail="Session bulunamadı")
    
    session = cv_sessions[session_id]
    return {
        "session_id": session_id,
        "skills": session["skills"],
        "experience_level": session["experience_level"],
        "focus_areas": session["focus_areas"]
    }


# Session'a erişim için helper
def get_cv_session_data(session_id: str) -> dict:
    """CV session verilerini al"""
    if session_id not in cv_sessions:
        return None
    return cv_sessions[session_id]
