"""
MockMatch - AI Powered Technical Interview Simulator
Streamlit Web Application
"""
import streamlit as st
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.interviewer import Interviewer
from src.cv_parser import CVParser
from src.rag_engine import RAGEngine, create_knowledge_base
from src.report_generator import generate_pdf_report
from config import OLLAMA_MODEL, DATA_DIR, VECTOR_DB_DIR, INTERVIEW_LEVELS

# Page configuration
st.set_page_config(
    page_title="MockMatch - AI Mülakat Simülatörü",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .skill-tag {
        display: inline-block;
        background: #e0e7ff;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        margin: 0.2rem;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize Streamlit session state variables."""
    if 'interviewer' not in st.session_state:
        st.session_state.interviewer = None
    if 'interview_started' not in st.session_state:
        st.session_state.interview_started = False
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'cv_uploaded' not in st.session_state:
        st.session_state.cv_uploaded = False
    if 'cv_summary' not in st.session_state:
        st.session_state.cv_summary = None
    if 'current_score' not in st.session_state:
        st.session_state.current_score = 0
    if 'question_count' not in st.session_state:
        st.session_state.question_count = 0
    if 'rag_ready' not in st.session_state:
        st.session_state.rag_ready = False
    if 'interview_level' not in st.session_state:
        st.session_state.interview_level = "mid"


def check_rag_status():
    """Check if RAG database is ready."""
    if VECTOR_DB_DIR.exists() and any(VECTOR_DB_DIR.iterdir()):
        st.session_state.rag_ready = True
        return True
    return False


def render_sidebar():
    """Render the sidebar with settings and status."""
    with st.sidebar:
        st.markdown("## 🎯 MockMatch")
        st.markdown("---")
        
        # Status indicators
        st.markdown("### 📊 Sistem Durumu")
        
        # Ollama status
        ollama_status = "🟢 Hazır" if st.session_state.interviewer else "🔴 Bağlantı Bekleniyor"
        st.markdown(f"**Ollama ({OLLAMA_MODEL}):** {ollama_status}")
        
        # RAG status
        rag_status = "🟢 Hazır" if st.session_state.rag_ready else "🟡 Veritabanı Yok"
        st.markdown(f"**RAG Engine:** {rag_status}")
        
        st.markdown("---")
        
        # RAG Database management
        st.markdown("### 📚 Bilgi Tabanı")
        
        pdf_count = len(list(DATA_DIR.glob("*.pdf"))) if DATA_DIR.exists() else 0
        md_count = len(list(DATA_DIR.glob("*.md"))) if DATA_DIR.exists() else 0
        st.markdown(f"**Doküman:** {pdf_count} PDF + {md_count} MD")
        
        if st.button("🔄 Veritabanını Oluştur", use_container_width=True):
            with st.spinner("Veritabanı oluşturuluyor..."):
                try:
                    success = create_knowledge_base()
                    if success:
                        st.session_state.rag_ready = True
                        st.success("✅ Veritabanı oluşturuldu!")
                    else:
                        st.error("❌ Doküman bulunamadı. data/ klasörüne PDF/MD ekleyin.")
                except Exception as e:
                    st.error(f"Hata: {e}")
        
        st.markdown("---")
        
        # Interview stats
        if st.session_state.interview_started:
            st.markdown("### 📈 Mülakat İstatistikleri")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Soru", st.session_state.question_count)
            with col2:
                avg_score = st.session_state.current_score
                st.metric("Ort. Puan", f"{avg_score:.1f}/10")
        
        st.markdown("---")
        
        # Reset button
        if st.button("🔄 Yeni Mülakat", type="secondary", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def render_cv_upload():
    """Render CV upload section."""
    st.markdown('<h1 class="main-header">🎯 MockMatch</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI Destekli Teknik Mülakat Simülatörü</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 📄 CV'nizi Yükleyin")
        st.markdown("Mülakata başlamak için PDF formatında CV'nizi yükleyin.")
        
        uploaded_file = st.file_uploader(
            "CV Seçin (PDF)",
            type=['pdf'],
            help="Sadece PDF formatı desteklenmektedir."
        )
        
        if uploaded_file is not None:
            with st.spinner("CV analiz ediliyor..."):
                try:
                    # Parse CV
                    parser = CVParser()
                    cv_text = parser.parse_pdf(uploaded_file)
                    
                    if cv_text:
                        st.session_state.cv_summary = parser.get_cv_summary()
                        st.session_state.cv_uploaded = True
                        
                        # Show CV preview
                        st.success("✅ CV başarıyla yüklendi!")
                        
                        with st.expander("📋 CV Analizi", expanded=True):
                            summary = st.session_state.cv_summary
                            
                            col_a, col_b = st.columns(2)
                            with col_a:
                                st.markdown(f"**Deneyim Seviyesi:** {summary['experience_level']}")
                                st.markdown(f"**Odak Alanları:** {', '.join(summary['focus_areas'])}")
                            with col_b:
                                st.markdown(f"**Tespit Edilen Beceri:** {summary['skill_count']} adet")
                            
                            st.markdown("**Beceriler:**")
                            skills_html = " ".join([f'<span class="skill-tag">{skill}</span>' for skill in summary['skills'][:15]])
                            st.markdown(skills_html, unsafe_allow_html=True)
                        
                        # Level selector
                        st.markdown("---")
                        st.markdown("### 🎚️ Mülakat Seviyesi Seçin")
                        
                        level_options = {
                            "junior": "🟢 Junior (0-2 yıl) - Temel kavramlar",
                            "mid": "🟡 Mid-Level (2-5 yıl) - Best practices",
                            "senior": "🔴 Senior (5+ yıl) - Sistem tasarımı"
                        }
                        
                        selected_level = st.selectbox(
                            "Seviye",
                            options=list(level_options.keys()),
                            format_func=lambda x: level_options[x],
                            index=1,
                            help="Seçilen seviyeye göre soru zorluğu ve derinliği değişir."
                        )
                        st.session_state.interview_level = selected_level
                        
                        # Show level description
                        level_config = INTERVIEW_LEVELS[selected_level]
                        st.info(f"📋 {level_config['description']}")
                        
                        # Start interview button
                        if st.button("🚀 Mülakata Başla", type="primary", use_container_width=True):
                            with st.spinner("Mülakatçı hazırlanıyor..."):
                                try:
                                    st.session_state.interviewer = Interviewer(level=st.session_state.interview_level)
                                    uploaded_file.seek(0)  # Reset file pointer
                                    st.session_state.interviewer.start_interview(uploaded_file)
                                    st.session_state.interview_started = True
                                    
                                    # Generate first question
                                    first_question = st.session_state.interviewer.generate_question()
                                    st.session_state.messages.append({
                                        "role": "assistant",
                                        "content": f"Merhaba! CV'nizi inceledim. Mülakata başlıyoruz.\n\n**İlk Soru:**\n{first_question}"
                                    })
                                    st.session_state.question_count = 1
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Hata: {e}")
                                    st.info("💡 Ollama'nın çalıştığından emin olun: `ollama serve`")
                    else:
                        st.error("❌ CV okunamadı!")
                        
                except Exception as e:
                    st.error(f"❌ CV işlenirken hata: {e}")


def render_chat():
    """Render the chat interface."""
    st.markdown("## 💬 Mülakat")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if st.session_state.interviewer and not st.session_state.interviewer.session.is_complete:
        if prompt := st.chat_input("Cevabınızı yazın..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get interviewer response
            with st.chat_message("assistant"):
                with st.spinner("Değerlendiriliyor..."):
                    response = st.session_state.interviewer.chat(prompt)
                    st.markdown(response)
            
            st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Update stats
            if st.session_state.interviewer.session:
                st.session_state.question_count = st.session_state.interviewer.session.total_questions
                st.session_state.current_score = st.session_state.interviewer.session.average_score
            
            st.rerun()
    elif st.session_state.interviewer and st.session_state.interviewer.session.is_complete:
        st.success("🎉 Mülakat tamamlandı!")
        
        # Show final stats
        session = st.session_state.interviewer.session
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Toplam Soru", session.total_questions)
        with col2:
            st.metric("Ortalama Puan", f"{session.average_score:.1f}/10")
        with col3:
            grade = "Başarılı" if session.average_score >= 6 else "Geliştirilmeli"
            st.metric("Sonuç", grade)
            
        # PDF Report
        st.markdown("---")
        if st.button("📄 Raporu Oluştur (PDF)", use_container_width=True):
            with st.spinner("PDF hazırlanıyor..."):
                # Prepare data
                session_data = {
                    "average_score": session.average_score,
                    "cv_summary": st.session_state.cv_summary,
                    "questions": [
                        {
                            "question": q.question,
                            "answer": q.answer,
                            "score": q.score,
                            "feedback": q.feedback
                        } for q in session.questions
                    ]
                }
                
                pdf_path = generate_pdf_report(session_data)
                
                with open(pdf_path, "rb") as pdf_file:
                    st.download_button(
                        label="⬇️ PDF İndir",
                        data=pdf_file,
                        file_name="mockmatch_report.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )


def main():
    """Main application entry point."""
    init_session_state()
    check_rag_status()
    render_sidebar()
    
    if st.session_state.interview_started:
        render_chat()
    else:
        render_cv_upload()


if __name__ == "__main__":
    main()
