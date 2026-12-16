import chromadb
from sentence_transformers import SentenceTransformer

# Connect to existing ChromaDB
from src.data_process.config import CHROMA_FOLDER



# Connect to persistent database
client = chromadb.PersistentClient(path=CHROMA_FOLDER)

# Load existing collection
collection = client.get_collection(
    name="interview_collection"
)

# Load embedding model
MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)



'''
semantic search for user input questions
'''
def semantic_search(query, top_k=5):

    # Convert query into embedding
    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    # Format results
    retrieved_results = []

    for i in range(len(results["ids"][0])):
        
        distance = results["distances"][0][i]

        retrieved_results.append({
            "rank": i + 1,
            "document_id": results["metadatas"][0][i]["document_id"],
            "question_number": results["metadatas"][0][i]["question_number"],
            "interview_date": results["metadatas"][0][i]["interview_date"],
            "question_answer": results["documents"][0][i],
            "distance": distance,
            "similarity": 1 - distance
        })

    return retrieved_results


'''
# Test retrieval
query = "What was the situation as you saw it in 1957 in South Africa?"
# query = "You took it in what year?" #"This would be October 1956?" 
# query = "What influenced people to pursue a career in international development?"

results = semantic_search(query, top_k=5)
for result in results:
    print(f"\n{'='*70}")
    print(f"Rank: {result['rank']}")
    print(f"Interview: {result['document_id']}")
    print(f"Question: {result['question_number']}")
    print(f"Date: {result['interview_date']}")
    print(f"Similarity: {result['similarity']:.4f}")
    print(result['question_answer'])
'''
