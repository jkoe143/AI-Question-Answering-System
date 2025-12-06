from sentence_transformers import SentenceTransformer
from setup_db import connect_db
import document_manager

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def submit_query(user_id, query_text, k=3):
    if not document_manager.index:
        print("No documents available for this query")
        return []
    
    conn = connect_db()
    cur = conn.cursor()
    try:
        q_emb = model.encode([query_text], normalize_embeddings=True)
        scores, idxs = document_manager.index.search(q_emb, k)
        
        results = []
        
        for rank, (i, s) in enumerate(zip(idxs[0], scores[0]), 1):
            doc_id = document_manager.chunk_to_doc[i]
            results.append({
                'rank': rank, 
                'score': float(s), 
                'chunk': document_manager.chunks[i], 
                'doc_id': doc_id
            })
        
        cur.execute("INSERT INTO query_logs (user_id, query_text, k_returned) VALUES (%s, %s, %s) RETURNING id",
                   (user_id, query_text, k))
        query_id = cur.fetchone()[0]
        
        inserted_docs = set()
        for result in results:
            doc_id = result['doc_id']
            if doc_id not in inserted_docs:
                cur.execute("INSERT INTO query_documents (query_id, document_id, rank, score) VALUES (%s, %s, %s, %s)",
                           (query_id, doc_id, result['rank'], result['score']))
                inserted_docs.add(doc_id)
        
        conn.commit()
        return results
    except Exception as e:
        conn.rollback()
        print(f"Query error: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def get_query_logs(user_id):
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, query_text, asked_at, k_returned FROM query_logs WHERE user_id = %s ORDER BY asked_at DESC",
                   (user_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()