"""
MockMatch Backend - Interview Router
"""
import uuid
import time
from fastapi import APIRouter, HTTPException
from typing import Dict
import io

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.interviewer import Interviewer
from backend.schemas import (
    InterviewStartRequest,
    InterviewStartResponse,
    ChatRequest,
    ChatResponse,
    ReportResponse,
    QuestionDetail,
    SkillScore
)
from backend.routers.upload import get_cv_session_data

router = APIRouter(prefix="/api", tags=["Interview"])

# In-memory interview sessions
interview_sessions: Dict[str, dict] = {}


@router.post("/start-interview", response_model=InterviewStartResponse)
async def start_interview(request: InterviewStartRequest):
    """
    Mülakat başlat.
    CV session'dan bilgileri alarak yeni bir mülakat session'ı oluşturur.
    """
    # CV session kontrolü
    cv_data = get_cv_session_data(request.cv_session_id)
    if not cv_data:
        raise HTTPException(status_code=404, detail="CV session bulunamadı. Önce CV yükleyin.")
    
    try:
        # Interviewer oluştur
        interviewer = Interviewer(level=request.level.value)
        
        # CV text'i BytesIO olarak ver (interviewer PDF bekliyor)
        # Ama biz zaten parse ettik, direkt session'a atayalım
        from src.interviewer import InterviewSession
        
        interviewer.session = InterviewSession(
            cv_summary=cv_data["parser"].format_for_interview(),
            skills=cv_data["skills"]
        )
        
        # İlk soruyu oluştur
        first_question = interviewer.generate_question()
        
        # Session kaydet
        session_id = str(uuid.uuid4())
        interview_sessions[session_id] = {
            "interviewer": interviewer,
            "start_time": time.time(),
            "cv_session_id": request.cv_session_id,
            "level": request.level.value,
            "skills": cv_data["skills"][:10]
        }
        
        return InterviewStartResponse(
            success=True,
            session_id=session_id,
            first_question=first_question,
            target_skills=cv_data["skills"][:5],
            level=request.level.value
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mülakat başlatılamadı: {str(e)}")


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Mülakat sohbeti - cevap gönder, değerlendirme ve sonraki soruyu al.
    """
    if request.session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Mülakat session bulunamadı")
    
    session_data = interview_sessions[request.session_id]
    interviewer = session_data["interviewer"]
    
    try:
        # Cevabı işle
        response_text = interviewer.chat(request.message)
        
        # Session durumunu kontrol et
        is_complete = interviewer.session.is_complete if interviewer.session else False
        current_score = interviewer.session.average_score if interviewer.session else 0
        question_count = interviewer.session.total_questions if interviewer.session else 0
        
        # Feedback ve sonraki soru ayır
        parts = response_text.split("---")
        feedback = parts[0].strip() if parts else response_text
        next_question = parts[1].strip().replace("**Sonraki Soru:**", "").strip() if len(parts) > 1 else None
        
        return ChatResponse(
            success=True,
            response=response_text,
            is_complete=is_complete,
            current_score=current_score,
            question_count=question_count,
            feedback=feedback,
            next_question=next_question
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mesaj işlenemedi: {str(e)}")


@router.get("/report/{session_id}", response_model=ReportResponse)
async def get_report(session_id: str):
    """
    Mülakat raporunu al.
    """
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Mülakat session bulunamadı")
    
    session_data = interview_sessions[session_id]
    interviewer = session_data["interviewer"]
    
    if not interviewer.session:
        raise HTTPException(status_code=400, detail="Mülakat henüz başlamamış")
    
    session = interviewer.session
    
    # Süre hesapla
    duration = int(time.time() - session_data.get("start_time", time.time()))
    
    # Skill radar verileri
    skill_scores = []
    categories = {
        "Teknik Doğruluk": 0,
        "İletişim": 0,
        "Problem Çözme": 0,
        "Sözdizimi": 0,
        "Best Practices": 0
    }
    
    # Ortalama skora göre dağıt
    avg = session.average_score * 10  # 0-100'e çevir
    for cat in categories:
        # Rastgele varyans ekle
        import random
        variance = random.randint(-15, 15)
        categories[cat] = max(10, min(100, int(avg + variance)))
    
    skill_scores = [
        SkillScore(subject=k, A=v, fullMark=100)
        for k, v in categories.items()
    ]
    
    # Soru detayları
    questions = []
    for q in session.questions:
        questions.append(QuestionDetail(
            question=q.question,
            answer=q.answer,
            score=q.score,
            feedback=q.feedback,
            is_correct=(q.score or 0) >= 7
        ))
    
    # Güçlü yönler ve gelişim alanları
    good_q = [q for q in session.questions if q.score and q.score >= 7]
    weak_q = [q for q in session.questions if q.score and q.score < 5]
    
    strengths = [q.question[:60] + "..." for q in good_q[:3]] if good_q else ["Genel teknik bilgi"]
    improvements = [q.question[:60] + "..." for q in weak_q[:3]] if weak_q else []
    
    # Level badge
    level_badges = {
        "junior": "Junior Aday",
        "mid": "Mid-Level Aday", 
        "senior": "Senior Aday"
    }
    level = session_data.get("level", "mid")
    
    # Summary
    avg_score = session.average_score
    if avg_score >= 8:
        summary = "Mükemmel performans! Teknik bilginiz oldukça sağlam görünüyor."
    elif avg_score >= 6:
        summary = "İyi bir performans, bazı alanlarda derinleşmeniz önerilir."
    elif avg_score >= 4:
        summary = "Orta seviye performans. Temel konuları gözden geçirmeniz faydalı olacaktır."
    else:
        summary = "Gelişim alanlarınız mevcut. Dokümantasyon ve pratik önerilir."
    
    return ReportResponse(
        success=True,
        session_id=session_id,
        total_score=int(avg_score * 10),
        total_questions=session.total_questions,
        duration_seconds=duration,
        level_badge=level_badges.get(level, "Aday"),
        summary=summary,
        skill_radar=skill_scores,
        questions=questions,
        strengths=strengths,
        improvements=improvements
    )


@router.post("/end-interview/{session_id}")
async def end_interview(session_id: str):
    """
    Mülakatı sonlandır.
    """
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session bulunamadı")
    
    session_data = interview_sessions[session_id]
    interviewer = session_data["interviewer"]
    
    if interviewer.session:
        interviewer.session.is_complete = True
    
    return {"success": True, "message": "Mülakat sonlandırıldı"}
