"""
MockMatch Backend - Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class InterviewLevel(str, Enum):
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"


# ============== CV Upload ==============

class CVAnalysisResponse(BaseModel):
    """CV analiz sonuçları"""
    success: bool
    session_id: str = Field(..., description="CV session ID - mülakat başlatmak için gerekli")
    score: int = Field(..., ge=0, le=100, description="Genel CV puanı")
    ats_score: int = Field(..., ge=0, le=100, description="ATS uyumluluk puanı")
    structure_score: int = Field(..., ge=0, le=100, description="Yapısal bütünlük puanı")
    experience_level: str
    skills: List[str]
    focus_areas: List[str]
    skill_count: int
    suggestion: Optional[str] = None



# ============== Interview ==============

class InterviewStartRequest(BaseModel):
    """Mülakat başlatma isteği"""
    level: InterviewLevel = InterviewLevel.MID
    cv_session_id: str = Field(..., description="CV upload sonrası alınan session ID")


class InterviewStartResponse(BaseModel):
    """Mülakat başlatma yanıtı"""
    success: bool
    session_id: str
    first_question: str
    target_skills: List[str]
    level: str


class ChatRequest(BaseModel):
    """Mülakat mesaj isteği"""
    session_id: str
    message: str


class ChatResponse(BaseModel):
    """Mülakat mesaj yanıtı"""
    success: bool
    response: str
    is_complete: bool = False
    current_score: Optional[float] = None
    question_count: int = 0
    feedback: Optional[str] = None
    next_question: Optional[str] = None


# ============== Report ==============

class QuestionDetail(BaseModel):
    """Soru detayı"""
    question: str
    answer: Optional[str]
    score: Optional[int]
    feedback: Optional[str]
    is_correct: bool = False


class SkillScore(BaseModel):
    """Yetenek puanı"""
    subject: str
    score: int = Field(..., alias="A")
    full_mark: int = Field(default=100, alias="fullMark")
    
    class Config:
        populate_by_name = True


class ReportResponse(BaseModel):
    """Mülakat raporu"""
    success: bool
    session_id: str
    total_score: int
    total_questions: int
    duration_seconds: int
    level_badge: str
    summary: str
    skill_radar: List[SkillScore]
    questions: List[QuestionDetail]
    strengths: List[str]
    improvements: List[str]


# ============== Health ==============

class HealthResponse(BaseModel):
    """Sistem durumu"""
    status: str
    rag_ready: bool
    ollama_ready: bool
    model_name: str
    document_count: int = 0
