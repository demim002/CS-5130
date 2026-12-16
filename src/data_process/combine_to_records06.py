from src.data_process.sections_to_qa04 import extract_qa_pairs
from src.data_process.sections_to_bg05 import extract_interview_date


'''
Prepare records(document id, profile, and Q&As)
'''
def create_records(pdf_path, sections):

    document_id = pdf_path.stem
    interview_date = None
    
    # Record 1: Header and interview policy
    if sections["header"]:
        interview_date = extract_interview_date(sections["header"])

    # Records 2: Individual Q&A pairs
    qa_pairs = extract_qa_pairs(sections["interview"])

    # store the data
    records = {
        "document_id": document_id,
        "interview_date": interview_date,
        "profile": sections["profile"],       # Records 3: interviewee profile
        "qa_pairs": qa_pairs
    }

    return records
