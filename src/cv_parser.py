"""
MockMatch CV Parser
Handles PDF CV loading and skill extraction.
"""
import re
from pathlib import Path
from typing import Dict, List, Optional, BinaryIO
import io

from pypdf import PdfReader


# Common technical skills to look for
TECH_SKILLS = {
    # Programming Languages
    'python', 'javascript', 'typescript', 'java', 'c++', 'c#', 'go', 'rust', 
    'php', 'ruby', 'swift', 'kotlin', 'scala', 'r', 'matlab',
    
    # Frontend
    'react', 'vue', 'angular', 'svelte', 'next.js', 'nuxt', 'html', 'css',
    'sass', 'tailwind', 'bootstrap', 'jquery',
    
    # Backend
    'node.js', 'express', 'fastapi', 'django', 'flask', 'spring', 'rails',
    'asp.net', 'laravel', 'nestjs',
    
    # Databases
    'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
    'dynamodb', 'cassandra', 'oracle', 'sqlite', 'firebase',
    
    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins',
    'github actions', 'gitlab ci', 'ansible', 'linux', 'nginx',
    
    # Data Science & ML
    'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'keras',
    'scikit-learn', 'pandas', 'numpy', 'spark', 'hadoop', 'nlp',
    
    # Other
    'git', 'rest api', 'graphql', 'microservices', 'agile', 'scrum',
    'jira', 'confluence', 'ci/cd'
}


class CVParser:
    """Parse and analyze CV documents."""
    
    def __init__(self):
        self.cv_text = None
        self.skills = []
        self.summary = None
    
    def parse_pdf(self, pdf_source) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_source: Can be a file path (str/Path) or a file-like object
            
        Returns:
            Extracted text from the PDF
        """
        try:
            if isinstance(pdf_source, (str, Path)):
                reader = PdfReader(str(pdf_source))
            else:
                # File-like object (e.g., from Streamlit upload)
                reader = PdfReader(pdf_source)
            
            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            self.cv_text = "\n".join(text_parts)
            return self.cv_text
            
        except Exception as e:
            print(f"❌ PDF okuma hatası: {e}")
            return ""
    
    def extract_skills(self, cv_text: Optional[str] = None) -> List[str]:
        """
        Extract technical skills from CV text.
        
        Args:
            cv_text: Optional CV text (uses stored text if not provided)
            
        Returns:
            List of detected technical skills
        """
        text = cv_text or self.cv_text
        if not text:
            return []
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in TECH_SKILLS:
            # Match whole words or with common variations
            patterns = [
                rf'\b{re.escape(skill)}\b',
                rf'\b{re.escape(skill.replace(" ", "-"))}\b',
                rf'\b{re.escape(skill.replace(".", ""))}\b',
            ]
            
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    found_skills.append(skill)
                    break
        
        self.skills = sorted(set(found_skills))
        return self.skills
    
    def get_experience_level(self, cv_text: Optional[str] = None) -> str:
        """
        Estimate experience level from CV text.
        
        Args:
            cv_text: Optional CV text
            
        Returns:
            Experience level: Junior, Mid-Level, or Senior
        """
        text = cv_text or self.cv_text
        if not text:
            return "Unknown"
        
        text_lower = text.lower()
        
        # Look for years of experience mentions
        year_patterns = [
            r'(\d+)\+?\s*(?:yıl|year|yıllık)',
            r'(\d+)\+?\s*years?\s*(?:of\s+)?experience',
        ]
        
        max_years = 0
        for pattern in year_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    years = int(match)
                    max_years = max(max_years, years)
                except ValueError:
                    continue
        
        # Also check for senior/lead/junior keywords
        if any(word in text_lower for word in ['senior', 'lead', 'principal', 'architect', 'kıdemli']):
            return "Senior"
        elif any(word in text_lower for word in ['junior', 'entry', 'intern', 'stajyer', 'başlangıç']):
            return "Junior"
        elif max_years >= 5:
            return "Senior"
        elif max_years >= 2:
            return "Mid-Level"
        elif max_years >= 0:
            return "Junior"
        
        return "Mid-Level"  # Default assumption
    
    def get_focus_areas(self, cv_text: Optional[str] = None) -> List[str]:
        """
        Determine main focus areas from CV.
        
        Args:
            cv_text: Optional CV text
            
        Returns:
            List of focus areas (e.g., Backend, Frontend, Data Science)
        """
        skills = self.extract_skills(cv_text)
        
        focus_areas = []
        
        # Categorize skills
        frontend_skills = {'react', 'vue', 'angular', 'svelte', 'next.js', 'html', 'css', 'javascript', 'typescript', 'tailwind'}
        backend_skills = {'python', 'java', 'node.js', 'express', 'django', 'flask', 'fastapi', 'spring', 'go', 'rust'}
        data_skills = {'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'spark', 'nlp'}
        devops_skills = {'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'terraform', 'jenkins', 'ci/cd'}
        mobile_skills = {'swift', 'kotlin', 'react native', 'flutter'}
        
        skill_set = set(skills)
        
        if skill_set & frontend_skills:
            focus_areas.append("Frontend")
        if skill_set & backend_skills:
            focus_areas.append("Backend")
        if skill_set & data_skills:
            focus_areas.append("Data Science / ML")
        if skill_set & devops_skills:
            focus_areas.append("DevOps / Cloud")
        if skill_set & mobile_skills:
            focus_areas.append("Mobile")
        
        return focus_areas if focus_areas else ["Genel Yazılım"]
    
    def get_cv_summary(self, cv_text: Optional[str] = None) -> Dict:
        """
        Generate a structured summary of the CV.
        
        Args:
            cv_text: Optional CV text
            
        Returns:
            Dictionary with CV analysis
        """
        text = cv_text or self.cv_text
        if not text:
            return {}
        
        skills = self.extract_skills(text)
        experience_level = self.get_experience_level(text)
        focus_areas = self.get_focus_areas(text)
        
        self.summary = {
            "experience_level": experience_level,
            "skills": skills,
            "focus_areas": focus_areas,
            "skill_count": len(skills),
            "cv_length": len(text),
            "raw_text": text[:2000] + "..." if len(text) > 2000 else text
        }
        
        return self.summary
    
    def format_for_interview(self, cv_text: Optional[str] = None) -> str:
        """
        Format CV summary for use in interview prompts.
        
        Args:
            cv_text: Optional CV text
            
        Returns:
            Formatted string for LLM consumption
        """
        summary = self.get_cv_summary(cv_text)
        
        if not summary:
            return "CV bilgisi bulunamadı."
        
        return f"""**Deneyim Seviyesi**: {summary['experience_level']}

**Tespit Edilen Beceriler** ({summary['skill_count']} adet):
{', '.join(summary['skills']) if summary['skills'] else 'Belirlenmedi'}

**Odak Alanları**: {', '.join(summary['focus_areas'])}

**CV Özeti**:
{summary['raw_text'][:1000]}...
"""


# Convenience functions
def parse_cv(pdf_source) -> str:
    """Parse a CV PDF and return text."""
    parser = CVParser()
    return parser.parse_pdf(pdf_source)

def extract_skills(cv_text: str) -> List[str]:
    """Extract skills from CV text."""
    parser = CVParser()
    return parser.extract_skills(cv_text)

def get_cv_summary(pdf_source) -> Dict:
    """Get complete CV summary."""
    parser = CVParser()
    parser.parse_pdf(pdf_source)
    return parser.get_cv_summary()


if __name__ == "__main__":
    import sys
    
    print("=" * 50)
    print("MockMatch CV Parser Test")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        parser = CVParser()
        
        print(f"\n📄 CV yükleniyor: {pdf_path}")
        text = parser.parse_pdf(pdf_path)
        
        if text:
            print(f"✅ {len(text)} karakter okundu\n")
            
            summary = parser.get_cv_summary()
            print("📋 CV Özeti:")
            print(f"   Deneyim: {summary['experience_level']}")
            print(f"   Beceri Sayısı: {summary['skill_count']}")
            print(f"   Beceriler: {', '.join(summary['skills'][:10])}...")
            print(f"   Odak Alanları: {', '.join(summary['focus_areas'])}")
    else:
        print("\nKullanım: python cv_parser.py <pdf_dosyası>")
