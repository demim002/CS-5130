import pandas as pd
from src.data_analysis.load_data01 import load_data


'''
turn categorical data to numerical
'''
def text_to_numerical():

    # Loading json data
    df = load_data()

    # Number of Q&A pairs per document
    df["qa_count"] = df["qa_pairs"].apply(
        lambda x: len(x) if isinstance(x, list) else 0
    )

    # Remove st, nd, rd, or th from the day numbers
    df["interview_date"] = df["interview_date"].str.replace(
        r"(\d+)(st|nd|rd|th)", r"\1", regex=True
    )

    # Convert to datetime smoothly
    df["interview_date"] = pd.to_datetime(df["interview_date"], errors="coerce")

    # Extract year
    df["interview_year"] = df["interview_date"].dt.year.astype("Int64")

    # Convert to new dataframe
    no_qa_df = df[
        ["document_id", "interview_date", "interview_year", "qa_count"]
    ].copy()

    # Build a dataframe with only Q&A
    qa_data = []
    for _, row in df.iterrows():
        if isinstance(row["qa_pairs"], list):
            for qa in row["qa_pairs"]:
                qa_data.append({
                    "document_id": row["document_id"],
                    "interview_date": row["interview_date"],
                    "question_number": qa.get("question_number"),
                    "question": qa.get("question", ""),
                    "answer": qa.get("answer", "")
                })
    qa_df = pd.DataFrame(qa_data)

    # Get the length of each question and answer
    qa_df["question_length"] = qa_df["question"].str.len()
    qa_df["answer_length"] = qa_df["answer"].str.len()

    # Remove text columns from Q&A dataframe
    qa_df = qa_df.drop(columns=["question", "answer"])

    return no_qa_df, qa_df
