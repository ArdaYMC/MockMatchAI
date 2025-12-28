/**
 * MockMatch API Service
 * Backend ile iletişim için API fonksiyonları
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Types
export interface CVAnalysisResponse {
    success: boolean;
    score: number;
    ats_score: number;
    structure_score: number;
    experience_level: string;
    skills: string[];
    focus_areas: string[];
    skill_count: number;
    suggestion: string | null;
    session_id?: string;
}

export interface InterviewStartResponse {
    success: boolean;
    session_id: string;
    first_question: string;
    target_skills: string[];
    level: string;
}

export interface ChatResponse {
    success: boolean;
    response: string;
    is_complete: boolean;
    current_score: number | null;
    question_count: number;
    feedback: string | null;
    next_question: string | null;
}

export interface SkillScore {
    subject: string;
    A: number;
    fullMark: number;
}

export interface QuestionDetail {
    question: string;
    answer: string | null;
    score: number | null;
    feedback: string | null;
    is_correct: boolean;
}

export interface ReportResponse {
    success: boolean;
    session_id: string;
    total_score: number;
    total_questions: number;
    duration_seconds: number;
    level_badge: string;
    summary: string;
    skill_radar: SkillScore[];
    questions: QuestionDetail[];
    strengths: string[];
    improvements: string[];
}

export interface HealthResponse {
    status: string;
    rag_ready: boolean;
    ollama_ready: boolean;
    model_name: string;
    document_count: number;
}

// Session storage for IDs
let cvSessionId: string | null = null;
let interviewSessionId: string | null = null;

/**
 * CV yükle ve analiz et
 */
export async function uploadCV(file: File): Promise<CVAnalysisResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/upload-cv`, {
        method: 'POST',
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'CV yüklenirken hata oluştu');
    }

    const data = await response.json();

    // Backend'den gelen session_id'yi kaydet
    cvSessionId = data.session_id;

    return data;
}



/**
 * Mülakat başlat
 */
export async function startInterview(level: 'junior' | 'mid' | 'senior' = 'mid'): Promise<InterviewStartResponse> {
    if (!cvSessionId) {
        throw new Error('Önce CV yüklemeniz gerekiyor');
    }

    const response = await fetch(`${API_BASE_URL}/start-interview`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            level: level,
            cv_session_id: cvSessionId,
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Mülakat başlatılamadı');
    }

    const data = await response.json();
    interviewSessionId = data.session_id;

    return data;
}

/**
 * Mülakat mesajı gönder
 */
export async function sendMessage(message: string): Promise<ChatResponse> {
    if (!interviewSessionId) {
        throw new Error('Aktif mülakat oturumu yok');
    }

    const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            session_id: interviewSessionId,
            message: message,
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Mesaj gönderilemedi');
    }

    return response.json();
}

/**
 * Mülakatı sonlandır
 */
export async function endInterview(): Promise<void> {
    if (!interviewSessionId) return;

    await fetch(`${API_BASE_URL}/end-interview/${interviewSessionId}`, {
        method: 'POST',
    });
}

/**
 * Mülakat raporunu al
 */
export async function getReport(): Promise<ReportResponse> {
    if (!interviewSessionId) {
        throw new Error('Aktif mülakat oturumu yok');
    }

    const response = await fetch(`${API_BASE_URL}/report/${interviewSessionId}`);

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Rapor alınamadı');
    }

    return response.json();
}

/**
 * Sistem durumunu kontrol et
 */
export async function checkHealth(): Promise<HealthResponse> {
    const response = await fetch(`${API_BASE_URL}/health`);

    if (!response.ok) {
        throw new Error('Sistem durumu kontrol edilemedi');
    }

    return response.json();
}

/**
 * RAG veritabanını yeniden oluştur
 */
export async function rebuildRAG(): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_BASE_URL}/rebuild-rag`, {
        method: 'POST',
    });

    return response.json();
}

/**
 * Session'ları temizle
 */
export function clearSessions(): void {
    cvSessionId = null;
    interviewSessionId = null;
}

/**
 * Mevcut interview session ID'sini al
 */
export function getInterviewSessionId(): string | null {
    return interviewSessionId;
}

/**
 * Mevcut CV session ID'sini al
 */
export function getCVSessionId(): string | null {
    return cvSessionId;
}
