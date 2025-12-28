"""
Debug RAG Engine
Inspect internal state of RAG engine (indices, documents).
"""
from src.rag_engine import get_engine
import pickle
import numpy as np
from config import VECTOR_DB_DIR

def debug():
    engine = get_engine()
    if not engine.load_knowledge_base():
        print("❌ DB load failed")
        return

    # 1. Check if ml_guide.md is in documents
    found = False
    ml_doc_ids = []
    for i, doc in enumerate(engine.documents):
        if "ml_guide.md" in doc['source']:
            found = True
            ml_doc_ids.append(i)
            print(f"✅ Found ml_guide.md at index {i}")
            print(f"   Content snippet: {doc['content'][:50]}...")
    
    if not found:
        print("❌ ml_guide.md NOT found in documents!")
        return

    # 2. Check BM25 tokens for this doc
    print("\n--- BM25 Token Check ---")
    if engine.bm25:
        # access hidden doc_freqs or similar if possible, or just check input corpus if we had it.
        # simpler: check if query words match the doc content as per simple split
        target_doc = engine.documents[ml_doc_ids[0]]
        tokens = target_doc['content'].lower().split()
        print(f"Tokens: {tokens}")
        print(f"Query 'cnn' in tokens? {'cnn' in tokens}")

    # 3. Check individual scores for 'CNN'
    query = "CNN"
    print(f"\n--- Search Scores for '{query}' ---")
    
    # Vector
    q_emb = engine.embeddings.embed(query)
    D, I = engine.index.search(np.array([q_emb]).astype('float32'), 100) # get more
    
    print("Vector Top Results:")
    for rank, idx in enumerate(I[0]):
        if idx in ml_doc_ids:
            print(f"   🎯 ml_guide.md found at Rank {rank} (Distance: {D[0][rank]})")
    
    # BM25
    tok_query = query.lower().split()
    scores = engine.bm25.get_scores(tok_query)
    top_n = np.argsort(scores)[::-1][:20]
    
    print("BM25 Top Results:")
    for rank, idx in enumerate(top_n):
        if idx in ml_doc_ids:
             print(f"   🎯 ml_guide.md found at Rank {rank} (Score: {scores[idx]})")
        else:
            # print what actually won
            pass#print(f"   Rank {rank}: {engine.documents[idx]['source']} ({scores[idx]})")

if __name__ == "__main__":
    debug()
