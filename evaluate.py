import time
from app.pipeline import SourceLensPipeline

def run_evaluation():
    print("========================================")
    print("      SourceLens AI - Evaluation        ")
    print("========================================")
    
    pipeline = SourceLensPipeline()
    if not pipeline.load_knowledge_base():
        print("[ERROR] Please run 'python main.py build' first to build the knowledge base.")
        return
        
    benchmark = [
        {"query": "What is the CLS token in BERT?", "expected_doc": "BERT.pdf"},
        {"query": "How does RAG reduce hallucinations?", "expected_doc": "RAG.pdf"},
        {"query": "What is self-attention?", "expected_doc": "Attention_Is_All_You_Need.pdf"},
        {"query": "How does FAISS perform approximate nearest neighbor search?", "expected_doc": "FAISS.pdf"},
        {"query": "What is prompt engineering?", "expected_doc": "Prompt_Engineering.md"}
    ]
    
    total_queries = len(benchmark)
    precision_sum = 0
    recall_sum = 0
    mrr_sum = 0
    time_sum = 0
    
    print(f"\nRunning {total_queries} benchmark queries...\n")
    
    for i, test in enumerate(benchmark, 1):
        query = test["query"]
        expected = test["expected_doc"]
        
        t0 = time.time()
        # Use retriever directly for speed, bypassing LLM
        results = pipeline.research_engine.retriever.retrieve(query, top_k=5)
        t_elapsed = time.time() - t0
        time_sum += t_elapsed
        
        retrieved_docs = [rc.chunk.source for rc in results]
        
        # Calculate Recall@5 (Did we find the document at all?)
        recall = 1.0 if expected in retrieved_docs else 0.0
        recall_sum += recall
        
        # Calculate Precision@5 (How many of the top 5 are the expected document?)
        # For this simple benchmark, we just count how many times the expected doc appears
        hits = sum(1 for doc in retrieved_docs if doc == expected)
        precision = hits / len(retrieved_docs) if retrieved_docs else 0
        precision_sum += precision
        
        # Calculate MRR (Mean Reciprocal Rank)
        mrr = 0.0
        for rank, doc in enumerate(retrieved_docs, 1):
            if doc == expected:
                mrr = 1.0 / rank
                break
        mrr_sum += mrr
        
        print(f"[{i}/{total_queries}] {query}")
        print(f"  Expected: {expected}")
        print(f"  Retrieved: {retrieved_docs}")
        print(f"  P@5: {precision:.2f} | R@5: {recall:.2f} | MRR: {mrr:.2f} | Time: {t_elapsed:.3f}s\n")
        
    avg_precision = precision_sum / total_queries
    avg_recall = recall_sum / total_queries
    avg_mrr = mrr_sum / total_queries
    avg_time = time_sum / total_queries
    
    status = "PASS" if avg_recall > 0.8 else "NEEDS IMPROVEMENT"
    
    print("========================================")
    print("           Evaluation Report            ")
    print("========================================")
    print(f"Queries Tested: {total_queries}")
    print(f"Precision@5   : {avg_precision:.2f}")
    print(f"Recall@5      : {avg_recall:.2f}")
    print(f"MRR           : {avg_mrr:.2f}")
    print(f"Avg Time      : {avg_time:.3f} sec")
    print(f"\nStatus        : {status}")
    print("========================================")

if __name__ == "__main__":
    run_evaluation()
