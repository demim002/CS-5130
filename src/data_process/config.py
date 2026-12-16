from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PDF_DIRECTORY = PROJECT_ROOT / "raw_data_500_pdfs" / "Roux Project Data"

OUTPUT_FILE = PROJECT_ROOT / "data" / "interview_dataset.json"

CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"
