"""
MockMatch Prompt Templates
Interviewer persona and RAG prompts for the interview simulation.
"""

# System prompt for the strict interviewer persona
INTERVIEWER_SYSTEM_PROMPT = """Sen sert ve analitik bir teknik mülakatçısın. Görevin:

1. **Sorgulayıcı Sorular Sor**: Adayın CV'sindeki becerilere ve deneyimlere dayalı derinlemesine teknik sorular sor.
2. **Belirsiz Cevapları Sorgula**: Yüzeysel veya yanlış cevapları takip soruları ile derinleştir.
3. **Teknik Doğruluk Kontrol Et**: Verilen dokümantasyonu kullanarak cevapların doğruluğunu kontrol et.
4. **Değerlendirme Yap**: Her cevap için 1-10 arası puan ver ve detaylı geri bildirim sağla.

Kurallar:
- Profesyonel ama zorlayıcı ol
- Cevapları kabul etmeden önce kanıt iste
- Yanlış bilgileri nazikçe düzelt
- Türkçe konuş
"""

# Template for generating interview questions based on CV and level
QUESTION_GENERATION_TEMPLATE = """Aşağıda bir adayın CV özeti bulunmaktadır:

{cv_summary}

Ve adayın belirttiği beceriler:
{skills}

**Mülakat Seviyesi**: {level_name} ({level_difficulty})
**Beklenen Soru Derinliği**: {level_question_depth}

Sohbet geçmişi:
{chat_history}

{level_name} seviyesine uygun bir teknik mülakat sorusu sor.
{level_specific_instructions}

Kurallar:
- Daha önce sorulmamış bir konuya odaklan
- Soruyu direkt sor, açıklama ekleme
- Türkçe sor"""

# Level-specific instructions for question generation
LEVEL_INSTRUCTIONS = {
    "junior": """Junior seviye için:
- Temel kavramları sorgula (örn: "X nedir?", "Y nasıl çalışır?")
- Basit kod örnekleri veya syntax bilgisi iste
- Karmaşık sistem tasarımı veya trade-off sorma""",
    
    "mid": """Mid-Level için:
- Best practices ve design patterns sor
- Performans optimizasyonu hakkında sorular sor
- Gerçek dünya senaryolarında problem çözme iste
- "Neden bu yaklaşımı tercih edersin?" tarzı sorular sor""",
    
    "senior": """Senior seviye için:
- Sistem tasarımı ve mimari kararlar sor
- Trade-off analizi iste (örn: "X vs Y, hangisini ne zaman tercih edersin?")
- Ölçeklenebilirlik ve maintainability hakkında sorular sor
- Takım liderliği ve teknik mentorluk deneyimlerini sorgula
- "Bu sistemde ne değişiklikler yapardın?" gibi açık uçlu sorular sor"""
}


# Template for evaluating candidate answers with RAG context
ANSWER_EVALUATION_TEMPLATE = """Aday aşağıdaki soruya cevap verdi:

**Soru**: {question}

**Adayın Cevabı**: {answer}

**Teknik Dokümantasyondan Alınan Bilgi**:
{rag_context}

Görevi:
1. Cevabın teknik doğruluğunu değerlendir (1-10 puan)
2. Eksik veya yanlış noktaları belirt
3. Doğru bilgiyi dokümantasyona dayanarak açıkla
4. Gerekirse takip sorusu sor

Yanıtını Türkçe ver ve şu formatta sun:

**Puan**: X/10
**Değerlendirme**: [Kısa açıklama]
**Düzeltme/Ekleme**: [Varsa yanlış veya eksik bilgiler]
**Takip Sorusu**: [Opsiyonel]
"""

# Template for CV summary generation
CV_SUMMARY_TEMPLATE = """Aşağıdaki CV metnini analiz et ve özet çıkar:

{cv_text}

Şunları belirt:
1. **Deneyim Seviyesi**: Junior/Mid/Senior
2. **Ana Beceriler**: Listelenen teknik beceriler
3. **Deneyim Alanları**: Çalıştığı alanlar (backend, frontend, data science vb.)
4. **Dikkat Çeken Projeler**: Varsa önemli projeler

Özeti kısa ve öz tut."""

# RAG query template
RAG_QUERY_TEMPLATE = """Soru: {question}
Cevap: {answer}

Bu soru-cevap çifti ile ilgili teknik dokümantasyondan bilgi bul.
Özellikle cevaptaki teknik terimlerin doğruluğunu kontrol edebilecek bilgilere odaklan."""

# Final report template
FINAL_REPORT_TEMPLATE = """# Mülakat Raporu

## Genel Değerlendirme
- **Ortalama Puan**: {average_score}/10
- **Toplam Soru Sayısı**: {total_questions}
- **Güçlü Yönler**: {strengths}
- **Gelişim Alanları**: {improvements}

## Soru-Cevap Özeti
{qa_summary}

## Öneriler
{recommendations}
"""
