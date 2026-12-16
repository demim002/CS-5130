from tqdm import tqdm

from .pdf_loader01 import load_pdf_files
from .pdf_to_text02 import extract_pdf_to_text
from .text_to_sections03 import extract_sections
from .combine_to_records06 import create_records
from .save_to_db07 import model, collection, save_to_chromadb
from .save_to_json08 import output_json

from .config import PDF_DIRECTORY



'''
process all pdf files
'''
def process_all_pdfs():

    pdf_files = load_pdf_files(PDF_DIRECTORY)

    print(f"Found {len(pdf_files)} PDF files")
    all_interviews = []

    for pdf_path in tqdm(pdf_files):

        try:

            # Step 1: Extract PDF text
            pages = extract_pdf_to_text(pdf_path)

            # Step 2: Separate sections
            sections = extract_sections(pages)

            # Step 3: Prepare records
            records = create_records(pdf_path, sections)

            # Step 4: Save all interview file into one json
            all_interviews.append(records)

            # Step 5: Generate embeddings and save
            save_to_chromadb(records)

        except Exception as e:
            print(f"Error processing {pdf_path.name}: {e}")

    # Save json file to local
    output_json(all_interviews)
    print("Processing completed!")


def search_interviews(query, top_k=5, record_type="qa"):

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"record_type": record_type}
    )

    for i in range(len(results["documents"][0])):

        print("\n-------------------------")

        print("Document:", results["metadatas"][0][i]["document_id"])

        print("Content:")
        print(results["documents"][0][i])

        print("Distance:", results["distances"][0][i])



