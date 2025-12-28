"""
MockMatch Interviewer
AI-powered technical interviewer using Ollama and RAG.
Pure implementation without LangChain to avoid PyTorch dependency.
"""
import requests
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from pathlib import Path
import re

import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import OLLAMA_MODEL, OLLAMA_BASE_URL, MAX_QUESTIONS, INTERVIEW_LEVELS
from src.prompts import (
    INTERVIEWER_SYSTEM_PROMPT,
    QUESTION_GENERATION_TEMPLATE,
    ANSWER_EVALUATION_TEMPLATE,
    LEVEL_INSTRUCTIONS
)
from src.rag_engine import RAGEngine, get_engine
from src.cv_parser import CVParser


class OllamaLLM:
    """Simple Ollama LLM client."""
    
    def __init__(self, model: str = "llama3.1", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")
    
    def generate(self, prompt: str, system: str = None, temperature: float = 0.7) -> str:
        """Generate a response from the LLM."""
        messages = []
        
        if system:
            messages.append({"role": "system", "content": system})
        
        messages.append({"role": "user", "content": prompt})
        
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature
                }
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"]


@dataclass
class InterviewQuestion:
    """Represents a single interview question and its evaluation."""
    question: str
    answer: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    rag_context: Optional[str] = None


@dataclass
class InterviewSession:
    """Manages a complete interview session."""
    cv_summary: str = ""
    skills: List[str] = field(default_factory=list)
    questions: List[InterviewQuestion] = field(default_factory=list)
    current_question_idx: int = 0
    is_complete: bool = False
    
    @property
    def average_score(self) -> float:
        """Calculate average score from answered questions."""
        scored = [q for q in self.questions if q.score is not None]
        if not scored:
            return 0.0
        return sum(q.score for q in scored) / len(scored)
    
    @property
    def total_questions(self) -> int:
        """Get total number of questions asked."""
        return len(self.questions)
    
    def get_chat_history(self) -> str:
        """Format chat history for prompt context."""
        if not self.questions:
            return "Henüz soru sorulmadı."
        
        history_parts = []
        for i, q in enumerate(self.questions, 1):
            history_parts.append(f"Soru {i}: {q.question}")
            if q.answer:
                history_parts.append(f"Cevap: {q.answer[:200]}...")
        
        return "\n".join(history_parts[-10:])  # Last 10 items


class Interviewer:
    """AI Technical Interviewer powered by Ollama and RAG."""
    
    def __init__(self, model_name: str = None, level: str = "mid"):
        self.model_name = model_name or OLLAMA_MODEL
        self.level = level if level in INTERVIEW_LEVELS else "mid"
        self.level_config = INTERVIEW_LEVELS[self.level]
        self.llm = None
        self.rag_engine = None
        self.cv_parser = CVParser()
        self.session: Optional[InterviewSession] = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize LLM and RAG engine."""
        print(f"🤖 Mülakatçı başlatılıyor (Model: {self.model_name})...")
        
        try:
            self.llm = OllamaLLM(
                model=self.model_name,
                base_url=OLLAMA_BASE_URL
            )
            # Test connection
            test = self.llm.generate("Merhaba", temperature=0.1)
            print("✅ LLM bağlantısı başarılı!")
        except Exception as e:
            print(f"❌ LLM bağlantı hatası: {e}")
            print("💡 Ollama'nın çalıştığından emin olun: ollama serve")
            raise
        
        try:
            self.rag_engine = get_engine()
            if not self.rag_engine.load_knowledge_base():
                print("⚠️ RAG veritabanı yüklenemedi, oluşturuluyor...")
                self.rag_engine.create_knowledge_base()
            print("✅ RAG engine hazır!")
        except Exception as e:
            print(f"⚠️ RAG engine yüklenemedi: {e}")
    
    def start_interview(self, cv_pdf) -> InterviewSession:
        """Start a new interview session with the given CV."""
        print("\n📋 CV analiz ediliyor...")
        
        cv_text = self.cv_parser.parse_pdf(cv_pdf)
        if not cv_text:
            raise ValueError("CV okunamadı!")
        
        cv_summary = self.cv_parser.format_for_interview()
        skills = self.cv_parser.skills
        
        print(f"✅ CV analizi tamamlandı!")
        print(f"   Tespit edilen beceri sayısı: {len(skills)}")
        
        self.session = InterviewSession(
            cv_summary=cv_summary,
            skills=skills
        )
        
        return self.session
    
    def generate_question(self) -> str:
        """Generate the next interview question based on CV and history."""
        if not self.session:
            raise ValueError("Önce start_interview() ile mülakat başlatın!")
        
        if self.session.total_questions >= MAX_QUESTIONS:
            self.session.is_complete = True
            return "Mülakat tamamlandı. Sonuçlarınız hazırlanıyor..."
        
        # Get level-specific instructions
        level_instructions = LEVEL_INSTRUCTIONS.get(self.level, LEVEL_INSTRUCTIONS["mid"])
        
        prompt = QUESTION_GENERATION_TEMPLATE.format(
            cv_summary=self.session.cv_summary,
            skills=", ".join(self.session.skills[:10]),
            chat_history=self.session.get_chat_history(),
            level_name=self.level_config["name"],
            level_difficulty=self.level_config["difficulty"],
            level_question_depth=self.level_config["question_depth"],
            level_specific_instructions=level_instructions
        )
        
        question = self.llm.generate(prompt, system=INTERVIEWER_SYSTEM_PROMPT)
        
        self.session.questions.append(InterviewQuestion(question=question.strip()))
        self.session.current_question_idx = len(self.session.questions) - 1
        
        return question.strip()
    
    def evaluate_answer(self, answer: str) -> Dict:
        """Evaluate the candidate's answer using RAG for fact-checking."""
        if not self.session or not self.session.questions:
            raise ValueError("Aktif soru bulunamadı!")
        
        current_q = self.session.questions[self.session.current_question_idx]
        current_q.answer = answer
        
        # Get RAG context
        rag_query = f"{current_q.question} {answer}"
        rag_context = "İlgili dokümantasyon bulunamadı."
        
        if self.rag_engine and self.rag_engine.index:
            rag_context = self.rag_engine.get_context_string(rag_query)
        
        current_q.rag_context = rag_context
        
        # Evaluate with LLM
        prompt = ANSWER_EVALUATION_TEMPLATE.format(
            question=current_q.question,
            answer=answer,
            rag_context=rag_context
        )
        
        evaluation = self.llm.generate(prompt, system=INTERVIEWER_SYSTEM_PROMPT)
        current_q.feedback = evaluation.strip()
        
        # Extract score
        score_match = re.search(r'(\d+)\s*/\s*10', evaluation)
        if score_match:
            current_q.score = int(score_match.group(1))
        else:
            current_q.score = 5
        
        return {
            "score": current_q.score,
            "feedback": current_q.feedback,
            "rag_context": rag_context
        }
    
    def get_final_report(self) -> str:
        """Generate the final interview report."""
        if not self.session:
            return "Mülakat verisi bulunamadı."
        
        good_questions = [q for q in self.session.questions if q.score and q.score >= 7]
        weak_questions = [q for q in self.session.questions if q.score and q.score < 5]
        
        strengths = [q.question[:50] + "..." for q in good_questions[:3]] if good_questions else []
        improvements = [q.question[:50] + "..." for q in weak_questions[:3]] if weak_questions else []
        
        qa_summary = ""
        for i, q in enumerate(self.session.questions, 1):
            qa_summary += f"\n### Soru {i}\n"
            qa_summary += f"**S:** {q.question}\n"
            qa_summary += f"**C:** {(q.answer or 'Cevaplanmadı')[:200]}...\n"
            qa_summary += f"**Puan:** {q.score or 'N/A'}/10\n"
        
        avg = self.session.average_score
        
        report = f"""# Mülakat Raporu

## Genel Değerlendirme
- **Ortalama Puan**: {avg:.1f}/10
- **Toplam Soru Sayısı**: {self.session.total_questions}
- **Güçlü Yönler**: {', '.join(strengths) if strengths else 'Değerlendirme yapılamadı'}
- **Gelişim Alanları**: {', '.join(improvements) if improvements else 'Genel olarak iyi performans'}

## Soru-Cevap Özeti
{qa_summary}

## Öneriler
{self._generate_recommendations()}
"""
        
        self.session.is_complete = True
        return report
    
    def _generate_recommendations(self) -> str:
        """Generate personalized recommendations."""
        if not self.session:
            return ""
        
        avg = self.session.average_score
        
        if avg >= 8:
            return "Mükemmel performans! Teknik bilginiz oldukça sağlam."
        elif avg >= 6:
            return "İyi bir temel var, bazı alanlarda derinleşmeniz gerekiyor."
        else:
            return "Temel konuları tekrar gözden geçirmenizi öneririz."
    
    def chat(self, message: str) -> str:
        """Simple chat interface for the interview."""
        if not self.session:
            return "Lütfen önce bir CV yükleyerek mülakata başlayın."
        
        if self.session.is_complete:
            return self.get_final_report()
        
        # If there's a pending question, evaluate the answer
        if self.session.questions and self.session.questions[-1].answer is None:
            evaluation = self.evaluate_answer(message)
            response = evaluation['feedback']
            
            if self.session.total_questions >= MAX_QUESTIONS:
                self.session.is_complete = True
                return response + "\n\n" + self.get_final_report()
            
            next_question = self.generate_question()
            return f"{response}\n\n---\n\n**Sonraki Soru:**\n{next_question}"
        
        # Generate first question
        question = self.generate_question()
        return f"Mülakat başlıyor!\n\n**İlk Soru:**\n{question}"


def create_interviewer(model_name: str = None) -> Interviewer:
    """Create a new interviewer instance."""
    return Interviewer(model_name)


if __name__ == "__main__":
    print("=" * 50)
    print("MockMatch Interviewer Test")
    print("=" * 50)
    
    interviewer = Interviewer()
    print("\n✅ Mülakatçı hazır!")
