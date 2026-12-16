from src.LLM.generate_answer import generate_answer
from src.data_retrieval.semantic_search import semantic_search


'''
pipeing for RAG with LLM
'''
def rag_query(question, top_k=5):

    # Retrieval
    retrieved_results = semantic_search(question, top_k)

    if not retrieved_results:
        return {
            "answer": "No relevant interviews were found.",
            "sources": []
        }

    # Augmentation + Generation
    answer = generate_answer(question, retrieved_results)

    return answer, retrieved_results