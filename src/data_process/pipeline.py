from tqdm import tqdm

from src.data_process.pdf_loader01 import load_pdf_files
from src.data_process.pdf_to_text02 import extract_pdf_to_text
from src.data_process.text_to_sections03 import extract_sections
from src.data_process.combine_to_records06 import create_records
from src.data_process.save_to_db07 import save_to_chromadb
from src.data_process.save_to_json08 import output_json
from src.data_process.config import PDF_DIRECTORY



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

            # Step 3: Prepare records (for header, profile and Q&As)
            records = create_records(pdf_path, sections)

            # Step 4: Save all interview file into one json
            all_interviews.append(records)

            # Step 5: Generate embeddings and save to chromadb
            save_to_chromadb(records)

        except Exception as e:
            print(f"Error processing {pdf_path.name}: {e}")

    # Save json file to local
    output_json(all_interviews)
    print("Processing completed!")



