"""
Test Hybrid Search
Verifies that RRF works and retrieves relevant context for specific keywords.
"""
from src.rag_engine import get_engine
import sys

def test_search():
    print("🚀 Hybrid Arama Testi Başlatılıyor...")
    engine = get_engine()
    
    # Load DB (this might fail if DB is currently being written, but we'll try)
    if not engine.load_knowledge_base():
        print("❌ Veritabanı yüklenemedi (muhtemelen oluşturma devam ediyor).")
        return

    queries = [
        "CNN nedir ve nerelerde kullanılır?",
        "React useEffect hook nasıl çalışır?",
        "CAP teoremi nedir?",
        "Docker ve Kubernetes farkı nedir?",
    ]
    
    for q in queries:
        print(f"\n❓ Soru: {q}")
        print("-" * 50)
        results = engine.search_hybrid(q)
        
        if not results:
            print("❌ Sonuç bulunamadı.")
            continue
            
        for i, res in enumerate(results, 1):
            source = res['source']
            score = res.get('score', 0)
            content = res['content'][:100].replace('\n', ' ')
            print(f"{i}. [{score:.4f}] {source}: {content}...")
            
            # Simple content checks
            if "CNN" in q and "vision" not in content.lower() and "neural" not in content.lower():
                 if "prompt" in source.lower():
                     print("   ⚠️ UYARI: Prompt Engineering dokümanı geldi! (Hala halüsinasyon görüyor olabilir)")

if __name__ == "__main__":
    test_search()
