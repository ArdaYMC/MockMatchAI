"""
MockMatch RAG Engine
Hybrid Search implementation: FAISS (Vector) + BM25 (Keyword) + RRF (Reciprocal Rank Fusion).
"""
import os
import requests
from pathlib import Path
from typing import List, Optional, Dict, Tuple
from pypdf import PdfReader
import faiss
import numpy as np
import pickle
import shutil
from rank_bm25 import BM25Okapi

import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    DATA_DIR, 
    VECTOR_DB_DIR, 
    CHUNK_SIZE, 
    CHUNK_OVERLAP, 
    TOP_K_RESULTS,
    OLLAMA_BASE_URL
)


class OllamaEmbeddings:
    """Simple Ollama embeddings client."""
    
    def __init__(self, model: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")
    
    def embed(self, text: str) -> List[float]:
        """Embed a single text."""
        response = requests.post(
            f"{self.base_url}/api/embed",
            json={"model": self.model, "input": text}
        )
        response.raise_for_status()
        data = response.json()
        return data["embeddings"][0]
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple texts."""
        response = requests.post(
            f"{self.base_url}/api/embed",
            json={"model": self.model, "input": texts}
        )
        response.raise_for_status()
        data = response.json()
        return data["embeddings"]


class RAGEngine:
    """RAG Engine with Hybrid Search (Vector + Keyword) and RRF Fusion."""
    
    STOP_WORDS = {
        # Turkish
        "ve", "ile", "ne", "nedir", "nasıl", "neden", "kim", "hangi", "bu", "şu", "o",
        "bir", "daha", "en", "çok", "az", "kadar", "gibi", "için", "olan", "olarak",
        "var", "yok", "mi", "mı", "mu", "mü", "ama", "fakat", "lakin", "ancak",
        # English
        "and", "or", "the", "a", "an", "in", "on", "at", "to", "for", "of", "with",
        "by", "is", "are", "was", "were", "it", "this", "that", "what", "how", "why",
        "when", "where", "who", "which"
    }

    def __init__(self):
        self.embeddings = None
        self.index = None
        self.bm25 = None
        self.documents = []
        
        # Paths
        self.index_path = VECTOR_DB_DIR / "index.faiss"
        self.metadata_path = VECTOR_DB_DIR / "metadata.pkl"
        self.bm25_path = VECTOR_DB_DIR / "bm25.pkl"
        
        self._initialize()
    
    def _initialize(self):
        """Initialize models."""
        print("🔄 Ollama Embedding modeli bağlanıyor...")
        self.embeddings = OllamaEmbeddings(
            model="nomic-embed-text",
            base_url=OLLAMA_BASE_URL
        )
        VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
    
    def _chunk_text(self, text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
        """Split text into overlapping chunks."""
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
    
    def _load_files(self, data_path: Path) -> List[Dict]:
        """Load all supported files (PDF + MD)."""
        documents = []
        
        # PDF
        for pdf_file in data_path.glob("*.pdf"):
            try:
                reader = PdfReader(str(pdf_file))
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text and text.strip():
                        documents.append({
                            'content': text,
                            'source': pdf_file.name,
                            'page': i + 1,
                            'type': 'pdf'
                        })
            except Exception as e:
                print(f"⚠️ {pdf_file.name} okunamadı: {e}")
                
        # Markdown
        for md_file in data_path.glob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                documents.append({
                    'content': content,
                    'source': md_file.name,
                    'page': 'N/A',
                    'type': 'markdown'
                })
            except Exception as e:
                print(f"⚠️ {md_file.name} okunamadı: {e}")
                
        return documents

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text and remove stop words."""
        # Simple normalization: lower case and basic punctuation removal could be added here
        # For now, just split and filter
        import string
        text = text.lower()
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        tokens = text.split()
        return [t for t in tokens if t not in self.STOP_WORDS]

    def create_knowledge_base(self, data_path: Optional[Path] = None) -> bool:
        """Create FAISS index and BM25 index."""
        data_path = data_path or DATA_DIR
        
        raw_docs = self._load_files(data_path)
        if not raw_docs:
            print("❌ Doküman bulunamadı.")
            return False
            
        print(f"📄 Toplam {len(raw_docs)} kaynak doküman işleniyor...")
        
        # Chunking
        print("✂️ Parçalanıyor...")
        all_chunks = []
        all_metadatas = []
        tokenized_corpus = []  # For BM25
        
        for i, doc in enumerate(raw_docs):
            chunks = self._chunk_text(doc['content'])
            for j, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                # Tokenization for BM25
                tokenized_corpus.append(self._tokenize(chunk))
                
                all_metadatas.append({
                    'content': chunk,
                    'source': doc['source'],
                    'page': str(doc['page']),
                    'type': doc['type'],
                    'id': f"doc_{i}_chunk_{j}"
                })
        
        print(f"🧩 {len(all_chunks)} parça oluşturuldu.")
        
        # 1. Create BM25 Index
        print("📊 BM25 indeksi oluşturuluyor...")
        self.bm25 = BM25Okapi(tokenized_corpus)
        with open(self.bm25_path, 'wb') as f:
            pickle.dump(self.bm25, f)
            
        # 2. Create Vector Index
        print("🧬 Vektörler oluşturuluyor...")
        all_embeddings = []
        batch_size = 100
        total_batches = (len(all_chunks) + batch_size - 1) // batch_size
        
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i+batch_size]
            try:
                embeddings = self.embeddings.embed_batch(batch)
                all_embeddings.extend(embeddings)
                print(f"   Batch {i//batch_size + 1}/{total_batches}...", end='\r')
            except Exception as e:
                print(f"\n❌ Embedding hatası: {e}")
        
        if not all_embeddings:
            return False
            
        print("\n💾 Veritabanı kaydediliyor...")
        embedding_matrix = np.array(all_embeddings).astype('float32')
        self.index = faiss.IndexFlatL2(embedding_matrix.shape[1])
        self.index.add(embedding_matrix)
        faiss.write_index(self.index, str(self.index_path))
        
        self.documents = all_metadatas
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.documents, f)
            
        print("✅ Bilgi tabanı hazır!")
        return True
    
    def load_knowledge_base(self) -> bool:
        """Load FAISS, BM25 and metadata."""
        try:
            if not self.index_path.exists():
                return False
                
            self.index = faiss.read_index(str(self.index_path))
            
            with open(self.metadata_path, 'rb') as f:
                self.documents = pickle.load(f)
                
            if self.bm25_path.exists():
                with open(self.bm25_path, 'rb') as f:
                    self.bm25 = pickle.load(f)
            else:
                print("⚠️ BM25 indeksi eksik.")
                
            print(f"✅ RAG yüklendi ({self.index.ntotal} kayıt)")
            return True
        except Exception as e:
            print(f"❌ Yükleme hatası: {e}")
            return False

    def search_hybrid(self, query: str, k: int = TOP_K_RESULTS) -> List[Dict]:
        """
        Perform Hybrid Search using Reciprocal Rank Fusion (RRF).
        RRF Score = 1 / (60 + rank(vector)) + 1 / (60 + rank(bm25))
        """
        if self.index is None:
            if not self.load_knowledge_base():
                return []
        
        # Candidates Map: doc_id -> {'doc': doc, 'vector_rank': inf, 'bm25_rank': inf}
        candidates = {}
        
        # 1. Vector Search
        query_embedding = self.embeddings.embed(query)
        D, I = self.index.search(np.array([query_embedding]).astype('float32'), k)
        
        for rank, idx in enumerate(I[0]):
            if 0 <= idx < len(self.documents):
                doc = self.documents[idx]
                doc_id = doc['id']
                if doc_id not in candidates:
                    candidates[doc_id] = {'doc': doc, 'v_rank': float('inf'), 'b_rank': float('inf')}
                candidates[doc_id]['v_rank'] = rank + 1
        
        # 2. BM25 Search
        if self.bm25:
            tokenized_query = self._tokenize(query)
            # BM25 returns top N documents directly, we need to map back to IDs
            # To get specific ranks, we usually scan top-N
            # Since rank_bm25 get_top_n returns docs, we need to find their indices/IDs
            # NOTE: self.documents must be in same order as corpus for BM25.
            # To do this efficiently, we can use get_scores and sort.
            
            doc_scores = self.bm25.get_scores(tokenized_query)
            # Get top K indices
            top_indices = np.argsort(doc_scores)[::-1][:k]
            
            for rank, idx in enumerate(top_indices):
                doc = self.documents[idx]
                doc_id = doc['id']
                if doc_id not in candidates:
                    candidates[doc_id] = {'doc': doc, 'v_rank': float('inf'), 'b_rank': float('inf')}
                candidates[doc_id]['b_rank'] = rank + 1
        
        # 3. RRF Fusion
        rrf_k = 60
        fused_results = []
        
        for doc_id, data in candidates.items():
            v_score = 1 / (rrf_k + data['v_rank'])
            b_score = 1 / (rrf_k + data['b_rank'])
            final_score = v_score + b_score
            
            res = data['doc'].copy()
            res['score'] = final_score
            fused_results.append(res)
            
        # Sort by RRF score descending
        fused_results.sort(key=lambda x: x['score'], reverse=True)
        
        return fused_results[:3]  # Return top 3 highest scored

    def get_context_string(self, query: str) -> str:
        """Get formatted context."""
        results = self.search_hybrid(query)
        if not results:
            return "İlgili dokümantasyon bulunamadı."
            
        context = []
        for i, res in enumerate(results, 1):
            # Shorten source name for display
            src = res['source']
            if len(src) > 30: src = src[:27] + "..."
            
            context.append(
                f"[Kaynak {i}] {src} (S.{res['page']}):\n{res['content']}"
            )
        return "\n\n".join(context)

# Singleton
_engine = None
def get_engine():
    global _engine
    if _engine is None:
        _engine = RAGEngine()
    return _engine

def create_knowledge_base():
    return get_engine().create_knowledge_base()

if __name__ == "__main__":
    eng = RAGEngine()
    if input("Yeniden oluştur? (e/h): ") == 'e':
        eng.create_knowledge_base()
    
    while True:
        q = input("\nSoru (çıkış: q): ")
        if q == 'q': break
        
        print("\n--- Arama Sonuçları (RRF) ---")
        res = eng.search_hybrid(q)
        for i, r in enumerate(res, 1):
            print(f"\n{i}. [{r['score']:.4f}] {r['source']}:\n{r['content'][:200]}...")
