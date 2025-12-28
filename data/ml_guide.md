# Machine Learning & Deep Learning Interview Guide

## 1. Temel Kavramlar

### Supervised vs Unsupervised Learning
- **Supervised (Gözetimli):** Etiketli veri kullanılır (Input -> Output). Örn: Sınıflandırma (Classification), Regresyon.
- **Unsupervised (Gözetimsiz):** Etiketsiz veri. Örüntü bulma. Örn: Kümeleme (Clustering), Boyut İndirgeme (PCA).

### Bias-Variance Tradeoff
- **Bias (Yanlılık):** Modelin çok basit olması (Underfitting).
- **Variance (Varyans):** Modelin eğitim verisine aşırı uyum sağlaması, gürültüyü ezberlemesi (Overfitting).
- **Çözüm:** Regularization (L1/L2), Daha fazla veri, Cross-validation.

## 2. Deep Learning (Derin Öğrenme) Mimarikleri

### CNN (Convolutional Neural Networks)
Görüntü işleme (Computer Vision) için standarttır.
- **Convolution Layer:** Görüntüdeki özellikleri (kenar, köşe, doku) yakalar. Filtreler (kernels) kullanır.
- **Pooling (Havuzlama):** Boyutu küçültür, hesaplama yükünü azaltır (Max Pooling).
- **Kullanım:** Nesne tanıma, Görüntü sınıflandırma, Yüz tanıma.

### RNN & LSTM
Sıralı veriler (Zaman serileri, Metin) için kullanılır.
- **RNN (Recurrent Neural Network):** Geçmiş bilgiyi hatırlar ama "Vanishing Gradient" sorunu yaşar.
- **LSTM (Long Short-Term Memory):** Unutma kapıları (forget gate) ile uzun süreli bağımlılıkları öğrenir.

### Transformers
Modern NLP'nin kalbi (BERT, GPT).
- **Attention Mechanism:** Cümledeki her kelimenin diğerleriyle ilişkisine bakar (uzaklığa bakmaksızın).
- **Parallel Processing:** RNN'in aksine seri değil paralel çalışır, çok hızlı eğitilir.

## 3. LLM (Large Language Models)

### Eğitim Aşamaları
1. **Pre-training:** Devasa veride (Common Crawl, GitHub, Wikipedia) "bir sonraki kelimeyi tahmin etme" (Next Token Prediction) görevi. Gözetimsizdir.
   - *Veri Setleri:* Kaliteli, temizlenmiş, deduplicate edilmiş veri önemlidir (C4, The Pile).
2. **Fine-tuning (SFT):** Talimatları takip etmesi için soru-cevap çiftleriyle eğitilmesi (Supervised Fine-Tuning).
3. **RLHF (Reinforcement Learning from Human Feedback):** İnsan tercihine göre modelin çıktılarının ödüllendirilmesi.

### LLM Kavramları
- **Zero-shot Learning:** Modelin hiç örnek görmeden yeni bir görevi yapabilmesi.
- **Few-shot Learning:** Prompt içinde 1-2 örnek verilerek modelin yönlendirilmesi.
- **Hallucination (Halüsinasyon):** Modelin gerçekte olmayan bilgiyi uydurması.
- **Multimodal:** Sadece metin değil, görüntü ve ses de işleyebilen modeller (örn. GPT-4V, Gemini). Eğitim için resim-metin çiftleri (captioning datasets) kullanılır.

## 4. NLP Teknikleri

- **Tokenization:** Metni sayılara çevirme (WordPiece, BPE).
- **Embedding:** Kelimelerin anlam uzayında vektör olarak temsili (Word2Vec, BERT embeddings).
- **RAG (Retrieval-Augmented Generation):** LLM'in bilgisini dış kaynaklarla (vektör veritabanı) güncelleme tekniği.
