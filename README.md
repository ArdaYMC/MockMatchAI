# MockMatch 🎯

AI Destekli Teknik Mülakat Simülatörü

## 🚀 Özellikler

- **CV Analizi**: PDF CV'nizi yükleyin, sistem otomatik beceri tespiti yapar
- **RAG Tabanlı Sorgulama**: Teknik dökümanlardan bilgi çekerek cevapları doğrular
- **Sert Mülakatçı Personası**: Gerçek mülakat deneyimi için zorlayıcı sorular
- **Anlık Puanlama**: Her cevap 1-10 arası puanlanır
- **Fine-Tuned Model**: Özel eğitilmiş Llama 3.1 8B modeli (opsiyonel)

## 📋 Gereksinimler

- Python 3.10+
- 16GB RAM (minimum)
- Ollama yüklü

## 🔧 Kurulum

### 1. Ollama Kurulumu

[ollama.com/download](https://ollama.com/download) adresinden Ollama'yı indirin.

```bash
# Llama 3.1 modelini indir
ollama pull llama3.1
```

### 2. Python Ortamı

```bash
# Virtual environment oluştur
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Bağımlılıkları kur
pip install -r requirements.txt
```

### 3. RAG Veritabanı

`data/` klasörüne teknik PDF dökümanları ekleyin, ardından:

```bash
python -m src.rag_engine
```

### 4. Uygulamayı Başlat

```bash
streamlit run app.py
```

## 📁 Proje Yapısı

```
mulakat/
├── app.py                 # Streamlit UI
├── config.py              # Konfigürasyon
├── requirements.txt       # Bağımlılıklar
├── Modelfile              # Ollama model config
├── data/                  # PDF dökümanları
├── src/
│   ├── rag_engine.py      # RAG motoru
│   ├── cv_parser.py       # CV işleme
│   ├── interviewer.py     # Mülakatçı logic
│   └── prompts.py         # Prompt templates
├── vector_db/             # ChromaDB
├── models/                # Fine-tuned modeller
└── notebooks/
    └── fine_tuning.ipynb  # Colab notebook
```

## 🎓 Fine-Tuning (Opsiyonel)

Google Colab'da ücretsiz GPU ile model eğitimi:

1. `notebooks/fine_tuning.ipynb` dosyasını Colab'a yükleyin
2. Notebook'u çalıştırın
3. GGUF dosyasını indirin
4. `models/` klasörüne koyun
5. Ollama'ya import edin:

```bash
ollama create mockinterviewer -f Modelfile
```

## 📖 Kullanım

1. Uygulamayı başlatın
2. PDF CV'nizi yükleyin
3. "Mülakata Başla" butonuna tıklayın
4. Soruları cevaplayın
5. Mülakat sonunda rapor alın

## 🛠️ Teknoloji Stack

| Bileşen | Teknoloji |
|---------|-----------|
| LLM | Ollama + Llama 3.1 8B |
| RAG | ChromaDB + LangChain |
| Embedding | HuggingFace (multilingual) |
| Fine-Tuning | Unsloth + QLoRA |
| UI | Streamlit |

## 📄 Lisans

MIT License
