import chromadb
from sentence_transformers import SentenceTransformer
from src.data_process.config import CHROMA_FOLDER



# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

# Initialize embedding model
model = SentenceTransformer(MODEL_NAME)

# Initialize ChromaDB
client = chromadb.PersistentClient(path=CHROMA_FOLDER)
collection = client.get_or_create_collection(
    name="interview_collection",
    metadata={"hnsw:space": "cosine"}
)



'''
save to chromadb
'''
def save_to_chromadb(records, batch_size=64):

    qa_pairs = records["qa_pairs"]

    for start in range(0, len(qa_pairs), batch_size):

        batch = qa_pairs[start:start + batch_size]

        # Q&A pairs save both in the embedding
        texts = [
            f"Q: {record['question']}\nA: {record['answer']}"
            for record in batch
        ]

        # store the documents id
        ids = [
            f"{records['document_id']}_qa_{record['question_number']}"
            for record in batch
        ]

        # save the metadatas
        metadatas = [
            {
                "document_id": records["document_id"],
                "interview_date": records["interview_date"] or "",
                "record_type": "qa",
                "question_number": record["question_number"]
            }
            for record in batch
        ]

        # from text to vectors, embedding process
        embeddings = model.encode(
            texts,
            normalize_embeddings=True
        ).tolist()

        # update the info into chromadb
        collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )