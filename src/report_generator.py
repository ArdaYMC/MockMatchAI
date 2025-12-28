"""
MockMatch Report Generator
Generates PDF reports for interview sessions.
"""
from fpdf import FPDF
from datetime import datetime
from typing import Dict, List

class PDFReport(FPDF):
    def header(self):
        # Logo or Title
        self.set_font('Arial', 'B', 20)
        self.cell(0, 10, 'MockMatch - Mülakat Raporu', 0, 1, 'C')
        self.ln(5)
        
        # Line break
        self.set_line_width(0.5)
        self.line(10, 25, 200, 25)
        self.ln(10)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Sayfa {self.page_no()}/{{nb}} - Oluşturulma: {datetime.now().strftime("%d.%m.%Y %H:%M")}', 0, 0, 'C')

def clean_text(text: str) -> str:
    """Clean text for latin-1 encoding compatibility."""
    # Replace Turkish chars for standard fonts if not using a Unicode font
    # Note: For better Turkish support, a TTF font like DejaVuSans should be added.
    # Here we do a simple mapping for standard Latin-1 fallback or use try-except
    replacements = {
        'ğ': 'g', 'Ğ': 'G',
        'ü': 'u', 'Ü': 'U',
        'ş': 's', 'Ş': 'S',
        'ı': 'i', 'İ': 'I',
        'ö': 'o', 'Ö': 'O',
        'ç': 'c', 'Ç': 'C',
        '’': "'", '“': '"', '”': '"'
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

def generate_pdf_report(session_data: Dict, output_path: str = "report.pdf"):
    """
    Generate a PDF report from the interview session.
    """
    pdf = PDFReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Overview Section
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, clean_text('Genel Değerlendirme'), 0, 1, 'L')
    
    pdf.set_font('Arial', '', 12)
    score = session_data.get('average_score', 0)
    total = len(session_data.get('questions', []))
    
    pdf.cell(0, 8, clean_text(f"Ortalama Puan: {score:.1f}/10"), 0, 1)
    pdf.cell(0, 8, clean_text(f"Toplam Soru: {total}"), 0, 1)
    
    grade = "Basarili" if score >= 7 else "Gelistirilmeli"
    pdf.cell(0, 8, clean_text(f"Genel Sonuç: {grade}"), 0, 1)
    pdf.ln(5)
    
    # CV Summary
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, clean_text('Aday Profili'), 0, 1, 'L')
    pdf.set_font('Arial', '', 11)
    
    cv = session_data.get('cv_summary', {})
    if cv:
        pdf.multi_cell(0, 6, clean_text(f"Deneyim: {cv.get('experience_level', 'N/A')}"))
        if cv.get('focus_areas'):
            pdf.multi_cell(0, 6, clean_text(f"Odak Alanlari: {', '.join(cv['focus_areas'])}"))
        if cv.get('skills'):
            skills = ", ".join(cv['skills'][:10]) + ("..." if len(cv['skills']) > 10 else "")
            pdf.multi_cell(0, 6, clean_text(f"Beceriler: {skills}"))
    pdf.ln(5)
    
    # Q&A Details
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, clean_text('Soru Detayları'), 0, 1, 'L')
    
    for i, q in enumerate(session_data.get('questions', []), 1):
        pdf.set_font('Arial', 'B', 11)
        pdf.set_text_color(100, 100, 255)
        pdf.multi_cell(0, 6, clean_text(f"Soru {i}: {q['question']}"))
        
        pdf.set_text_color(0, 0, 0)
        pdf.set_font('Arial', 'I', 10)
        answer = q.get('answer', 'Cevaplanmadi')
        pdf.multi_cell(0, 6, clean_text(f"Cevap: {answer}"))
        
        pdf.set_font('Arial', 'B', 10)
        score_txt = f"Puan: {q.get('score', 0)}/10"
        pdf.cell(0, 6, clean_text(score_txt), 0, 1)
        
        if q.get('feedback'):
            pdf.set_font('Arial', '', 10)
            pdf.multi_cell(0, 6, clean_text(f"Geri Bildirim: {q['feedback']}"))
            
        pdf.ln(5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
    pdf.output(output_path)
    return output_path
