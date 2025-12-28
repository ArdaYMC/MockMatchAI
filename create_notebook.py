import json
import os
import glob

# Notebook structure
notebook = {
    "cells": [],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {
                "name": "ipython",
                "version": 3
            },
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.10.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

def add_markdown_cell(content):
    notebook["cells"].append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in content.split("\n")]
    })

def add_code_cell(content):
    notebook["cells"].append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in content.split("\n")]
    })

# --- CELL 1: Student Info ---
add_markdown_cell("""# RAG ve Fine-Tuning Projesi

**Ad Soyad:** İsmail Arda Yemci  
**Öğrenci Numarası:** 222803024
""")

# --- CELL 2: Video Link ---
add_markdown_cell("""## Video Sunum
**Link:** [Video Linkinizi Buraya Ekleyin] (Örn: YouTube veya Drive linki)
""")

# --- CELL 3: Setup (Updated for Hugging Face) ---
add_markdown_cell("""## Kurulum
Bu notebook Google Colab (T4 GPU) üzerinde çalıştırılmak üzere tasarlanmıştır. 
Ollama yerine doğrudan Hugging Face `transformers` ve `sentence-transformers` kütüphaneleri kullanılarak daha stabil bir ortam sağlanmıştır.
""")

add_code_cell("""# Gerekli Kütüphanelerin Kurulumu
!pip install -q -U torch transformers
!pip install -q accelerate peft bitsandbytes psutil
!pip install -q langchain langchain-community chromadb faiss-cpu rank_bm25
!pip install -q sentence-transformers
!pip install -q gradio
!pip install -q "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
!pip install -q --no-deps xformers trl

# Unsloth için psutil'i global namespace'e ekle (NameError fix)
import psutil
import builtins
builtins.psutil = psutil
print("✅ Kurulum tamamlandı!")
""")

# ... (Previous code remains, skipping to Interviewer section correction) ...


# --- CELL 4: Embedded Data (Dynamic Reading) ---
data_files = {}
# Read all markdown files from data/ directory
search_pattern = os.path.join("data", "*.md")
for file_path in glob.glob(search_pattern):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            filename = os.path.basename(file_path)
            content = f.read()
            # Escape backslashes for python string safety in repr
            data_files[filename] = content
    except Exception as e:
        print(f"Error reading {file_path}: {e}")

# Prepare dictionary string representation
data_repr = "{\n"
for fname, content in data_files.items():
    data_repr += f"    '{fname}': {repr(content)},\n"
data_repr += "}"

add_code_cell(f"""# Eğitim Verilerinin Belleğe Yüklenmesi
# Bu veriler harici dosyadan okunmak yerine notebook içine gömülmüştür.

training_data = {data_repr}

print(f"✅ {{len(training_data)}} adet teknik doküman belleğe yüklendi.")
keys = list(training_data.keys())
print(f"Örnek dosyalar: {{keys[:5]}}...")
""")

# --- CELL 5: Config & RAG Engine (Hugging Face Version) ---
rag_code = """import numpy as np
from typing import List, Dict, Optional
from rank_bm25 import BM25Okapi
import faiss
import string
import torch
from sentence_transformers import SentenceTransformer

# Config
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
TOP_K_RESULTS = 5

class LocalEmbeddings:
    def __init__(self, model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        print(f"📥 Embedding modeli yükleniyor: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        # SentenceTransformers handles batching automatically
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings.tolist()
            
    def embed(self, text: str) -> List[float]:
        return self.embed_batch([text])[0]

class RAGEngine:
    STOP_WORDS = {
        "ve", "ile", "ne", "nedir", "nasıl", "neden", "kim", "hangi", "bu", "şu", "o",
        "bir", "daha", "en", "çok", "az", "kadar", "gibi", "için", "olan", "olarak",
        "var", "yok", "mi", "mı", "mu", "mü", "ama", "fakat", "lakin", "ancak"
    }

    def __init__(self, raw_data_dict):
        self.raw_data = raw_data_dict
        self.embeddings = LocalEmbeddings()
        self.index = None
        self.bm25 = None
        self.documents = []
        self._initialize()
    
    def _chunk_text(self, text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
        chunks = []
        start = 0
        text_len = len(text)
        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk)
            start = end - overlap
        return chunks

    def _tokenize(self, text: str) -> List[str]:
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        tokens = text.split()
        return [t for t in tokens if t not in self.STOP_WORDS]

    def _initialize(self):
        print("🚀 RAG Sistemi başlatılıyor...")
        
        all_chunks = []
        all_metadatas = []
        tokenized_corpus = []
        
        # Process Embedded Data
        for filename, content in self.raw_data.items():
            chunks = self._chunk_text(content)
            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                tokenized_corpus.append(self._tokenize(chunk))
                all_metadatas.append({
                    'content': chunk,
                    'source': filename,
                    'id': f"{filename}_{i}"
                })
        
        if not all_chunks:
            print("❌ Veri bulunamadı!")
            return

        print(f"📄 {len(all_chunks)} parça işleniyor...")

        # 1. BM25 Index
        self.bm25 = BM25Okapi(tokenized_corpus)
        
        # 2. Vector Index
        try:
            print("🧬 Vektörler oluşturuluyor...")
            all_embeddings = []
            
            # Batch processing not strictly needed for sentence-transformers but good practice
            batch_size = 32
            for i in range(0, len(all_chunks), batch_size):
                batch = all_chunks[i:i+batch_size]
                emb = self.embeddings.embed_batch(batch)
                all_embeddings.extend(emb)
            
            embedding_matrix = np.array(all_embeddings).astype('float32')
            self.index = faiss.IndexFlatL2(embedding_matrix.shape[1])
            self.index.add(embedding_matrix)
            self.documents = all_metadatas
            print("✅ RAG Veritabanı hazır!")
        except Exception as e:
            print(f"⚠️ Vektör DB hatası: {e}")

    def search_hybrid(self, query: str, k: int = TOP_K_RESULTS):
        if not self.index or not self.bm25:
            return []
            
        candidates = {}
        
        # Vector Search
        try:
            q_emb = self.embeddings.embed(query)
            D, I = self.index.search(np.array([q_emb]).astype('float32'), k)
            for rank, idx in enumerate(I[0]):
                if 0 <= idx < len(self.documents):
                    doc = self.documents[idx]
                    candidates[doc['id']] = {'doc': doc, 'v_rank': rank+1, 'b_rank': 100}
        except Exception: pass

        # BM25 Search
        tokenized_query = self._tokenize(query)
        doc_scores = self.bm25.get_scores(tokenized_query)
        top_indices = np.argsort(doc_scores)[::-1][:k]
        
        for rank, idx in enumerate(top_indices):
            doc = self.documents[idx]
            if doc['id'] not in candidates:
                candidates[doc['id']] = {'doc': doc, 'v_rank': 100, 'b_rank': rank+1}
            else:
                candidates[doc['id']]['b_rank'] = rank + 1
        
        # RRF Fusion
        results = []
        rrf_k = 60
        for doc_id, data in candidates.items():
            score = (1 / (rrf_k + data['v_rank'])) + (1 / (rrf_k + data['b_rank']))
            res = data['doc'].copy()
            res['score'] = score
            results.append(res)
            
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:3]

    def get_context(self, query: str) -> str:
        results = self.search_hybrid(query)
        if not results: return "İlgili doküman bulunamadı."
        return "\\n\\n".join([f"[Kaynak: {r['source']}]\\n{r['content']}" for r in results])

rag_engine = RAGEngine(training_data)
"""
add_code_cell(rag_code)

# --- CELL 6: Interviewer & LLM (Unsloth Version - Fixes RoPE Error) ---
interviewer_code = """from unsloth import FastLanguageModel
import torch

# Unsloth ile model yükleme (RoPE hatası yok)
max_seq_length = 2048
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit",
    max_seq_length = max_seq_length,
    dtype = None,
    load_in_4bit = True,
)
# Inference mode için optimize et
FastLanguageModel.for_inference(model)
print("✅ LLM (Unsloth) Hazır!")

class LocalLLM:
    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer
    
    def generate(self, prompt, system=None):
        full_prompt = ""
        if system:
            full_prompt += f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\\n\\n{system}<|eot_id|>"
        
        full_prompt += f"<|start_header_id|>user<|end_header_id|>\\n\\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\\n\\n"
        
        inputs = self.tokenizer(full_prompt, return_tensors="pt").to("cuda")
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs, 
                max_new_tokens=512,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
        response = self.tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        return response.strip()

class Interviewer:
    SYSTEM_PROMPT = "Sen sert ve analitik bir teknik mülakatçısın. Adayın cevaplarını teknik doğruluk, derinlik ve netlik açısından değerlendir. Türkçe konuş."
    
    def __init__(self, rag_engine, llm, level="mid"):
        self.rag = rag_engine
        self.llm = llm
        self.level = level
        self.history = []
        
    def generate_question(self, topic="Genel Yazılım"):
        prompt = f"Seviye: {self.level}. Konu: {topic}. Bana bu konuda teknik bir mülakat sorusu sor. Sadece soruyu yaz."
        return self.llm.generate(prompt, self.SYSTEM_PROMPT)
        
    def evaluate_answer(self, question, answer):
        context = self.rag.get_context(question + " " + answer)
        prompt = (
            f"Soru: {question}\\n"
            f"Cevap: {answer}\\n\\n"
            f"Referans Bilgi:\\n{context}\\n\\n"
            "Bu cevabı referans bilgiye göre değerlendir. 10 üzerinden puan ver. Eksikleri söyle."
        )
        return self.llm.generate(prompt, self.SYSTEM_PROMPT)

# LLM ve Interviewer'ı başlat
llm = LocalLLM(model, tokenizer)
interviewer = Interviewer(rag_engine, llm)
print("✅ Interviewer Hazır!")
"""
add_code_cell(interviewer_code)

# --- CELL 7: Fine Tuning Dataset ---
add_markdown_cell("""# II. Fine-Tuning Bölümü
Unsloth kullanarak Llama 3.1 8B modelini teknik mülakat için fine-tune etme.

## Eğitim Veri Seti
Aşağıda teknik mülakat soru-cevap çiftlerinden oluşan örnek bir eğitim veri seti bulunmaktadır.
""")

training_dataset_code = '''# Eğitim Veri Seti - Teknik Mülakat Soru-Cevap Çiftleri
interview_training_data = [
    # Python Soruları
    {
        "instruction": "Python'da list ve tuple arasındaki fark nedir?",
        "input": "",
        "output": """List ve tuple arasındaki temel farklar:

1. **Değiştirilebilirlik (Mutability)**:
   - List: Mutable (değiştirilebilir) - elemanları eklenebilir, silinebilir, güncellenebilir
   - Tuple: Immutable (değiştirilemez) - oluşturulduktan sonra değiştirilemez

2. **Syntax**:
   - List: Köşeli parantez `[1, 2, 3]`
   - Tuple: Normal parantez `(1, 2, 3)`

3. **Performans**:
   - Tuple, list'e göre daha hızlıdır çünkü immutable
   - Tuple daha az bellek kullanır

4. **Kullanım Alanları**:
   - List: Değişecek veriler için (alışveriş listesi, kullanıcı listesi)
   - Tuple: Sabit veriler için (koordinatlar, veritabanı kayıtları)

5. **Hash**:
   - Tuple hashable, dictionary key olarak kullanılabilir
   - List hashable değil, dictionary key olamaz"""
    },
    {
        "instruction": "Python'da decorator nedir ve nasıl çalışır?",
        "input": "",
        "output": """Decorator, bir fonksiyonu alıp, ona ekstra işlevsellik ekleyen ve yeni bir fonksiyon döndüren higher-order function'dır.

**Temel Yapı:**
```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print("Fonksiyon çağrılmadan önce")
        result = func(*args, **kwargs)
        print("Fonksiyon çağrıldıktan sonra")
        return result
    return wrapper

@my_decorator
def say_hello(name):
    print(f"Merhaba {name}")
```

**Yaygın Kullanım Alanları:**
1. Logging
2. Authentication/Authorization
3. Caching (@lru_cache)
4. Rate limiting
5. Timing/Profiling

**Önemli Noktalar:**
- `@functools.wraps(func)` kullanmak orijinal fonksiyon metadatasını korur
- Decorator'lar stack'lenebilir (birden fazla decorator uygulanabilir)"""
    },
    {
        "instruction": "RESTful API tasarımında best practice'ler nelerdir?",
        "input": "",
        "output": """RESTful API Best Practices:

**1. URI Tasarımı:**
- İsimler kullan, fiiller değil: `/users` ✓, `/getUsers` ✗
- Çoğul isimler kullan: `/users`, `/products`
- Hiyerarşik yapı: `/users/{id}/orders`

**2. HTTP Metodları:**
- GET: Okuma
- POST: Oluşturma
- PUT: Tam güncelleme
- PATCH: Kısmi güncelleme
- DELETE: Silme

**3. Status Codes:**
- 200: Başarılı
- 201: Kaynak oluşturuldu
- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 500: Server Error

**4. Versiyonlama:**
- URL: `/api/v1/users`
- Header: `Accept: application/vnd.api.v1+json`

**5. Pagination:**
```json
{
  "data": [...],
  "pagination": {"page": 1, "limit": 20, "total": 100}
}
```

**6. Error Handling:**
Tutarlı hata formatı kullan, açıklayıcı mesajlar ver."""
    },
    {
        "instruction": "SQL'de JOIN türleri nelerdir? Örneklerle açıkla.",
        "input": "",
        "output": """SQL JOIN Türleri:

**1. INNER JOIN:**
Her iki tabloda da eşleşen kayıtları döndürür.
```sql
SELECT * FROM orders o
INNER JOIN customers c ON o.customer_id = c.id
```

**2. LEFT (OUTER) JOIN:**
Sol tablodaki tüm kayıtlar + sağda eşleşenler
```sql
SELECT * FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
```
→ Sipariş vermemiş müşteriler de dahil

**3. RIGHT (OUTER) JOIN:**
Sağ tablodaki tüm kayıtlar + solda eşleşenler

**4. FULL OUTER JOIN:**
Her iki tablodaki tüm kayıtlar, eşleşme yoksa NULL

**5. CROSS JOIN:**
Kartezyen çarpım - tüm kombinasyonlar
```sql
SELECT * FROM colors CROSS JOIN sizes
```

**6. SELF JOIN:**
Bir tablonun kendisiyle join'lenmesi
```sql
SELECT e.name, m.name as manager
FROM employees e
JOIN employees m ON e.manager_id = m.id
```

**Performans İpucu:** JOIN'lerde index kullanmak sorgu performansını artırır."""
    },
    {
        "instruction": "Microservices mimarisi nedir? Avantaj ve dezavantajları nelerdir?",
        "input": "",
        "output": """Microservices Mimarisi:

**Tanım:** Büyük uygulamayı küçük, bağımsız servisler olarak tasarlama yaklaşımı. Her servis tek bir iş fonksiyonuna odaklanır.

**Avantajları:**
1. **Bağımsız Deployment:** Her servis ayrı deploy edilebilir
2. **Teknoloji Çeşitliliği:** Her servis farklı dil/framework kullanabilir
3. **Ölçeklenebilirlik:** Sadece ihtiyaç duyulan servisler scale edilir
4. **Fault Isolation:** Bir servis çökerse diğerleri etkilenmez
5. **Takım Bağımsızlığı:** Küçük takımlar bağımsız çalışabilir

**Dezavantajları:**
1. **Komplekslik:** Dağıtık sistem yönetimi zor
2. **Network Overhead:** Servisler arası iletişim gecikme ekler
3. **Data Consistency:** Distributed transaction yönetimi karmaşık
4. **Testing:** End-to-end test yapmak zorlaşır
5. **DevOps Gereksinimi:** CI/CD, container orchestration bilgisi gerekir

**Ne Zaman Kullanmalı:**
- Büyük, karmaşık uygulamalar
- Farklı ölçekleme gereksinimleri olan modüller
- Birden fazla takımın paralel çalıştığı projeler

**Ne Zaman Kullanmamalı:**
- Küçük projeler
- Startup MVP'leri
- DevOps deneyimi olmayan ekipler"""
    },
    {
        "instruction": "Big O notasyonu nedir? Yaygın complexity'leri örneklerle açıkla.",
        "input": "",
        "output": """Big O Notasyonu:

**Tanım:** Algoritmanın zaman veya alan karmaşıklığını ifade eden matematiksel notasyon. En kötü senaryoyu (worst case) gösterir.

**Yaygın Complexity'ler (hızdan yavaşa):**

**O(1) - Constant:**
```python
def get_first(arr):
    return arr[0]  # Array boyutu önemli değil
```

**O(log n) - Logarithmic:**
```python
# Binary Search
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target: return mid
        elif arr[mid] < target: left = mid + 1
        else: right = mid - 1
```

**O(n) - Linear:**
```python
def find_max(arr):
    max_val = arr[0]
    for num in arr:  # n kez döner
        if num > max_val: max_val = num
```

**O(n log n) - Linearithmic:**
- Merge Sort, Quick Sort (average)

**O(n²) - Quadratic:**
```python
def bubble_sort(arr):
    for i in range(len(arr)):
        for j in range(len(arr)):  # İç içe 2 döngü
            ...
```

**O(2^n) - Exponential:**
- Recursive Fibonacci (memoization olmadan)

**Karşılaştırma (n=1000):**
| Complexity | İşlem Sayısı |
|------------|-------------|
| O(1)       | 1           |
| O(log n)   | 10          |
| O(n)       | 1,000       |
| O(n log n) | 10,000      |
| O(n²)      | 1,000,000   |"""
    },
    {
        "instruction": "Docker nedir ve nasıl çalışır? Virtual machine'den farkı nedir?",
        "input": "",
        "output": """Docker:

**Tanım:** Uygulamaları container'lar içinde çalıştıran bir platform. Container, uygulamanın çalışması için gereken tüm bağımlılıkları içerir.

**Temel Kavramlar:**
1. **Image:** Container'ın blueprint'i (read-only template)
2. **Container:** Image'ın çalışan instance'ı
3. **Dockerfile:** Image build etmek için talimatlar
4. **Registry:** Image'ların depolandığı yer (Docker Hub)

**Temel Komutlar:**
```bash
docker build -t myapp .        # Image oluştur
docker run -p 8080:80 myapp    # Container çalıştır
docker ps                       # Çalışan container'ları listele
docker stop <container_id>      # Durdur
```

**Docker vs Virtual Machine:**

| Özellik | Docker | VM |
|---------|--------|-----|
| Başlatma | Saniyeler | Dakikalar |
| Boyut | MB | GB |
| OS | Host kernel paylaşımı | Tam OS |
| İzolasyon | Process-level | Hardware-level |
| Performans | Native'e yakın | Overhead var |
| Kaynak | Hafif | Ağır |

**Ne Zaman Docker:**
- Microservices
- CI/CD pipeline
- Hızlı deployment
- Dev/Prod tutarlılığı

**Ne Zaman VM:**
- Farklı OS gereksinimleri
- Güçlü izolasyon gereksinimi
- Legacy uygulamalar"""
    },
    {
        "instruction": "Git'te rebase ve merge arasındaki fark nedir?",
        "input": "",
        "output": """Git Merge vs Rebase:

**Merge:**
İki branch'i birleştirirken yeni bir merge commit oluşturur.
```bash
git checkout main
git merge feature
```
- ✓ Tarihçe korunur
- ✓ Non-destructive
- ✗ Karmaşık commit geçmişi oluşabilir

**Rebase:**
Feature branch'ini main branch'in üzerine taşır, commit'leri yeniden yazar.
```bash
git checkout feature
git rebase main
```
- ✓ Temiz, linear tarihçe
- ✓ Kolay code review
- ✗ Commit hash'leri değişir
- ✗ Shared branch'lerde tehlikeli

**Görsel Karşılaştırma:**

Merge sonrası:
```
main:    A---B---C---M
              \     /
feature:       D---E
```

Rebase sonrası:
```
main:    A---B---C---D'---E'
```

**Golden Rule:**
🚨 Public/shared branch'leri ASLA rebase etme!

**Ne Zaman Ne Kullanılır:**

| Durum | Tercih |
|-------|--------|
| Feature branch → main | Merge |
| Main değişikliklerini feature'a alma | Rebase |
| Açık PR varken | Merge |
| Local temizlik | Rebase |
| Takım çalışması | Merge (daha güvenli) |"""
    },
    {
        "instruction": "SOLID prensipleri nelerdir?",
        "input": "",
        "output": """SOLID Prensipleri:

**S - Single Responsibility Principle (SRP)**
Bir sınıf sadece tek bir sorumluluğa sahip olmalı.
```python
# Kötü: Hem kullanıcı hem email işlemi
class User:
    def save(self): ...
    def send_email(self): ...

# İyi: Sorumluluklar ayrı
class User:
    def save(self): ...

class EmailService:
    def send(self, user): ...
```

**O - Open/Closed Principle**
Sınıflar genişletmeye açık, değiştirmeye kapalı olmalı.

**L - Liskov Substitution Principle**
Alt sınıflar, üst sınıfların yerine geçebilmeli.

**I - Interface Segregation Principle**
Büyük interface'ler yerine küçük, özel interface'ler tercih edilmeli.
```python
# Kötü
class Worker:
    def work(self): ...
    def eat(self): ...  # Robot için anlamsız

# İyi
class Workable:
    def work(self): ...

class Eatable:
    def eat(self): ...
```

**D - Dependency Inversion Principle**
Üst seviye modüller alt seviye modüllere bağımlı olmamalı.
```python
# Kötü
class UserService:
    def __init__(self):
        self.db = MySQLDatabase()  # Concrete sınıfa bağımlı

# İyi
class UserService:
    def __init__(self, db: Database):  # Interface'e bağımlı
        self.db = db
```

**Neden Önemli:**
- Maintainability (bakım kolaylığı)
- Testability (test edilebilirlik)
- Flexibility (esneklik)
- Reusability (yeniden kullanılabilirlik)"""
    },
    {
        "instruction": "Kubernetes nedir ve temel bileşenleri nelerdir?",
        "input": "",
        "output": """Kubernetes (K8s):

**Tanım:** Container'ları otomatik olarak yöneten, ölçeklendiren ve dağıtan açık kaynaklı orkestrasyon platformu.

**Temel Bileşenler:**

**1. Pod:**
En küçük deployment birimi. Bir veya daha fazla container içerir.
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
  - name: app
    image: myapp:1.0
```

**2. Deployment:**
Pod'ların declarative güncellemelerini yönetir.
- Replica sayısı kontrolü
- Rolling update
- Rollback

**3. Service:**
Pod'lara sabit bir ağ endpoint'i sağlar.
- ClusterIP: İç erişim
- NodePort: Dış erişim (port)
- LoadBalancer: Cloud LB

**4. ConfigMap & Secret:**
Konfigürasyon ve hassas verileri yönetir.

**5. Namespace:**
Kaynakları mantıksal olarak ayırır.

**Master Node Bileşenleri:**
- API Server: Tüm iletişim buradan
- etcd: Cluster state veritabanı
- Scheduler: Pod'ları node'lara atar
- Controller Manager: Desired state'i kontrol eder

**Worker Node Bileşenleri:**
- Kubelet: Pod lifecycle yönetimi
- Kube-proxy: Network kuralları
- Container Runtime: Docker, containerd

**Temel Komutlar:**
```bash
kubectl get pods
kubectl apply -f deployment.yaml
kubectl scale deployment app --replicas=3
kubectl logs pod-name
```"""
    }
]

print(f"✅ {len(interview_training_data)} adet eğitim örneği hazırlandı.")
'''
add_code_cell(training_dataset_code)

# --- CELL 8: Fine Tuning Training Code ---
add_markdown_cell("""## Fine-Tuning Eğitimi
Aşağıdaki kod, yukarıdaki veri setini kullanarak modeli eğitir.
> **Not:** Eğitim yaklaşık 15-30 dakika sürebilir.
""")

fine_tuning_code = '''import psutil  # Unsloth SFTTrainer için gerekli
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import Dataset
from unsloth import FastLanguageModel

# Mevcut modeli eğitim moduna geçir ve LoRA adaptörleri ekle
# Not: model ve tokenizer önceki hücrede zaten yüklendi
FastLanguageModel.for_training(model)  # Training mode'a geç

model = FastLanguageModel.get_peft_model(
    model,
    r = 16,
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_alpha = 16,
    lora_dropout = 0,
    bias = "none",
    use_gradient_checkpointing = "unsloth",
)
print("✅ LoRA adaptörleri eklendi!")

# Prompt Template
def formatting_func(example):
    text = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Sen deneyimli bir teknik mülakatçısın. Soruları net ve kapsamlı bir şekilde cevapla.<|eot_id|><|start_header_id|>user<|end_header_id|>

{example['instruction']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{example['output']}<|eot_id|>"""
    return {"text": text}

# Dataset oluşturma
dataset = Dataset.from_list(interview_training_data)
dataset = dataset.map(formatting_func)
print(f"✅ Dataset hazır: {len(dataset)} örnek")

# Trainer ayarları
max_seq_length = 2048  # Önceki hücredeki ile aynı değer
trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 5,
        max_steps = 60,  # Hızlı demo için
        learning_rate = 2e-4,
        fp16 = True,
        logging_steps = 10,
        output_dir = "outputs",
        optim = "adamw_8bit",
        seed = 42,
    ),
)

print("🚀 Eğitim başlıyor...")
trainer.train()
print("✅ Eğitim tamamlandı!")
'''
add_code_cell(fine_tuning_code)

# --- CELL 9: GGUF Export ---
add_markdown_cell("""## Model Export (GGUF)
Eğitilen modeli GGUF formatında kaydederek yerel kullanım için indirin.
""")

gguf_export_code = '''# Modeli GGUF formatında kaydetme (Ollama için)
print("📦 GGUF formatına dönüştürülüyor...")
model.save_pretrained_gguf("interview_model_gguf", tokenizer, quantization_method = "q4_k_m")
print("✅ Model kaydedildi: interview_model_gguf/")

# Colab'dan bilgisayara indirme
from google.colab import files
import os

gguf_file = "interview_model_gguf/unsloth.Q4_K_M.gguf"
if os.path.exists(gguf_file):
    print(f"📥 İndirme başlıyor: {gguf_file}")
    files.download(gguf_file)
else:
    print("⚠️ GGUF dosyası bulunamadı. Önce eğitimi tamamlayın.")
'''
add_code_cell(gguf_export_code)

add_markdown_cell("""### Modeli Yerel Arayüzde Kullanma
Modeli GGUF olarak indirdikten sonra yerel bilgisayarınızda şu adımlarla kullanabilirsiniz:

1. **Modelfile Oluşturun**:
   ```dockerfile
   FROM ./unsloth.Q4_K_M.gguf
   SYSTEM "Sen yardımsever bir teknik mülakat asistanısın."
   ```

2. **Ollama'ya Yükleyin**:
   ```bash
   ollama create my-interview-model -f Modelfile
   ```

3. **Uygulamada Kullanın**:
   `app.py` veya `config.py` dosyanızda model ismini `my-interview-model` olarak güncelleyin.
""")

# --- CELL 8: Interactive Interview (Text Based) ---
text_interface_code = """import time

def start_interview_simulation():
    print("🎯 MockMatch - AI Teknik Mülakat Simülatörü Baslatiliyor...\\n")
    print("-" * 50)
    
    # Kullanıcı bilgileri
    name = input("Adınız Soyadınız: ") or "Aday"
    print(f"\\nMerhaba {name}!")
    
    print("Seviyeler: Junior, Mid, Senior")
    level = input("Hangi seviyede mülakat yapmak istersiniz? (Varsayılan: Mid): ").capitalize() or "Mid"
    
    # Mülakatçıyı ayarla
    interviewer.level = level
    print(f"\\n✅ {level} seviyesinde mülakat başlıyor. Çıkmak için 'cikis' yazabilirsiniz.\\n")
    print("-" * 50)
    
    # Döngü
    question_count = 1
    while True:
        print(f"\\n[Soru {question_count}] Hazırlanıyor...")
        try:
            question = interviewer.generate_question()
            print(f"\\n🤖 MÜLAKATÇI:\\n{question}\\n")
            
            answer = input(f"👤 {name} (Cevabınız): ")
            
            if answer.lower() in ["cikis", "exit", "quit"]:
                print("\\n🛑 Mülakat sonlandırıldı. Teşekkürler!")
                break
                
            print("\\n🤔 Değerlendiriliyor...")
            evaluation = interviewer.evaluate_answer(question, answer)
            print(f"\\n📊 DEĞERLENDİRME:\\n{evaluation}\\n")
            print("-" * 50)
            
            question_count += 1
            # Rate limiting for polite API usage
            time.sleep(1)
        except Exception as e:
            print(f"\\n❌ Bir hata oluştu: {e}")
            break

# Simülasyonu başlatmak için:
if __name__ == "__main__":
    # Colab'da bu hücreyi çalıştırdığınızda mülakat input alanlarıyla başlar
    start_interview_simulation()
"""
add_code_cell(text_interface_code)

# Save
output_filename = "222803024_Ismail_Arda_Yemci.ipynb"
with open(output_filename, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2, ensure_ascii=False)

print(f"Notebook created: {output_filename}")
