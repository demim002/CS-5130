
'''
build prompt for LLM and setup query ouput format
'''
def build_prompt(question, hits):

    # rank the answer for semantic search
    ranked_hits = sorted(
        hits,
        key=lambda h: float(h.get("similarity", 0.0)),
        reverse=True,
    )

    context_blocks = []
    source_lines = []

    # only the first few ranks record would be needed according to similarity of the semantic search
    for rank, hit in enumerate(ranked_hits, 1):
        doc_id = hit.get("document_id", "unknown")
        q_num = hit.get("question_number", "unknown")
        sim = float(hit.get("similarity", 0.0))
        sim_str = f"{sim:.4f}"

        question_answer = hit.get("question_answer", "")
        context_blocks.append(
            f"[Source {rank}]\n"
            f"Doc_id: {doc_id}\n"
            f"Question_Num: {q_num}\n"
            f"Similarity: {sim_str}\n\n"
            f"{question_answer}"
        )

        # source come from and ranking for output with LLM
        source_lines.append(
            f"- Rank {rank}: Doc_id {doc_id}, Question_Num {q_num}, Similarity {sim_str}"
        )

    # source come from and ranking for output with LLM
    context = "\n".join(context_blocks)
    expected_sources = "\n".join(source_lines) if source_lines else "None"

    # the core prompt requirement for output LLM 
    messages = [
        {
            "role": "system",
            "content": """
You are an assistant specializing in historical diplomatic interviews
from the Association for Diplomatic Studies and Training (ADST).

Answer using ONLY the provided interview excerpts.

Instructions:
1. Do not invent historical information.
2. If the sources lack sufficient information, say so.
3. Distinguish individual experiences from broader historical conclusions.
4. Do not make unsupported claims.
5. Organize the answer clearly and keep the answer body to no more than 200 words.
6. After the end of the answer, start a new section on the next line listing the sources used (or available excerpts) with their rank by similarity (1 = highest), Interview ID which is Doc_id, Question Number, and Similarity (4 decimal places, strictly less than 1.0000).
""".strip(),
        },
        {
            "role": "user",
            "content": f"""
Question:
{question}

Retrieved Interview Excerpts (ordered by similarity rank):
{context}

Source Metadata Reference:
{expected_sources}
""".strip(),
        },
    ]

    return messages