"""
Rebuild BM25 Index
Quickly rebuilds BM25 index using existing metadata and new tokenizer logic.
"""
from src.rag_engine import get_engine
import pickle
from rank_bm25 import BM25Okapi
import time

def rebuild():
    print("🚀 BM25 İndeksi yeniden oluşturuluyor...")
    start = time.time()
    
    engine = get_engine()
    
    # Load metadata only (no need for FAISS here strictly, but load_knowledge_base loads it)
    if not engine.index_path.exists() or not engine.metadata_path.exists():
        print("❌ Veritabanı dosyaları eksik.")
        return

    print("📂 Metadata yükleniyor...")
    with open(engine.metadata_path, 'rb') as f:
        engine.documents = pickle.load(f)
        
    print(f"📄 Toplam {len(engine.documents)} doküman işleniyor...")
    
    tokenized_corpus = []
    print("scissors Tokenizasyon (Stop Word'ler temizleniyor)...")
    
    for i, doc in enumerate(engine.documents):
        tokens = engine._tokenize(doc['content'])
        tokenized_corpus.append(tokens)
        if i % 1000 == 0:
            print(f"   {i}/{len(engine.documents)}...", end='\r')
            
    print(f"\n📊 BM25 hesaplanıyor...")
    engine.bm25 = BM25Okapi(tokenized_corpus)
    
    print("💾 Kaydediliyor...")
    with open(engine.bm25_path, 'wb') as f:
        pickle.dump(engine.bm25, f)
        
    print(f"✅ Bitti! Süre: {time.time() - start:.2f}s")

if __name__ == "__main__":
    rebuild()
