
import json
import os
import re
import unicodedata
from ollama import chat


###################################################################
# Settings


INPUT_FILE = "data/interview_dataset.json"
EMFD_FILE = "data/analysis/emfd_interview_scores.json"
OUTPUT_FILE = "data/analysis/moral_quote_support.json"

MODEL = "qwen3.5:4b"

CHUNK_SIZE = 4500
CHUNK_OVERLAP = 300


######################################################################
# Load data


with open(INPUT_FILE, encoding="utf-8") as f:
    data = json.load(f)

with open(EMFD_FILE, encoding="utf-8") as f:
    emfd_data = json.load(f)


# Create lookup dictionary for eMFD scores
emfd_lookup = {
    row.get("document_id"): row
    for row in emfd_data
    if row.get("document_id")
}

if os.path.exists(OUTPUT_FILE):

    with open(OUTPUT_FILE, encoding="utf-8") as f:
        saved_output = json.load(f)

    processed_interviews = saved_output.get(
        "processed_interviews", []
    )

else:

    processed_interviews = []


processed_ids = {
    item["document_id"]
    for item in processed_interviews
}


# skipped interviews
skipped_interviews = []


###########################################################################
# Foundation descriptions


foundation_descriptions = {
    "care": (
        "Compassion, protecting others, preventing harm, "
        "and concern for suffering."
    ),
    "fairness": (
        "Justice, equality, reciprocity, and fair treatment."
    ),
    "loyalty": (
        "Group commitment, solidarity, allegiance, "
        "and concern for one's group."
    ),
    "authority": (
        "Duty, legitimate authority, respect for institutions, "
        "and social order."
    ),
    "sanctity": (
        "Purity, sacredness, dignity, and avoiding degradation."
    )
}


#########################################################################
# Split combined text into overlapping chunks


def split_text(text, chunk_size, overlap):

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Try to end at a word boundary
        if end < len(text):

            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:

            chunks.append({
                "chunk_index": len(chunks),
                "start": start,
                "end": end,
                "text": chunk
            })

        if end >= len(text):
            break

        start = end - overlap

    return chunks


####################################################################
# Normalize text for quote validation


def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    # Normalize quotation marks
    text = text.replace("“", '"')
    text = text.replace("”", '"')
    text = text.replace("‘", "'")
    text = text.replace("’", "'")

    # Normalize dashes
    text = text.replace("–", "-")
    text = text.replace("—", "-")

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip().casefold()


############################################################################
# Qwen system prompt


system_prompt = """
You are assisting with a research project analyzing moral
language in diplomatic interviews.
Your task is to identify passages that provide evidence related
to a specified moral foundation.

Important instructions:
1. Examine the passage in its entirety.
2. Identify statements that genuinely relate to the specified
   moral foundation.
3. The target foundation is a hypothesis to investigate,
   not a conclusion that must be supported.
4. Do not assume the foundation is present just because it is
   the target of the analysis.
5. Do not infer personal beliefs unless the text supports them.
6. Do not assume describing an action means endorsing it.
7. Distinguish between the interviewee's own reasoning and
   descriptions of other people's behavior.
8. Copy each quote exactly from the supplied passage.
9. Do not paraphrase or combine separate passages into a quote.
10. If there is no relevant evidence, return an empty evidence list.
11. It is acceptable for a passage to contain no evidence.
12. Provide a brief explanation grounded in the quote.

Return JSON only.
"""


##########################################################################################
# Find evidence using Qwen


def find_evidence(chunk_text, highest_foundation):

    foundation_description = foundation_descriptions[
        highest_foundation
    ]

    prompt = f"""
The moral foundation being examined is: {highest_foundation}

Description:
{foundation_description}

Analyze the following interview passage for evidence related
to this moral foundation.

INTERVIEW PASSAGE:

{chunk_text}

Find zero to 5 relevant excerpts.

For each excerpt, provide:
- quote: Exact text copied from the passage.
- interpretation: Why the quote relates to the foundation.
- relation: One of "supports", "complicates", or "incidental".

"supports" means the passage provides meaningful evidence
related to the foundation.

"complicates" means the passage provides relevant evidence
but also challenges or weakens the interpretation.

"incidental" means relevant words appear without clearly
expressing the underlying moral concern.

Do not force evidence where none exists.

Return this JSON structure:

{{
    "evidence": [
        {{
            "quote": "Exact quote from passage",
            "interpretation": "Explanation",
            "relation": "supports"
        }}
    ]
}}
"""

    response = chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        format="json",
        think=False,
        options={
            "temperature": 0
        }
    )

    content = response.message.content

    if not content or not content.strip():
        raise ValueError("Qwen returned empty content")

    return json.loads(content)


#############################################################
# Save progress


def save_progress():

    os.makedirs("data/analysis", exist_ok=True)

    output = {
        "model": MODEL,
        "analysis_method": "combined_answers",
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "processed_interview_count": len(processed_interviews),
        "skipped_interview_count": len(skipped_interviews),
        "processed_interviews": processed_interviews,
        "skipped_interviews": skipped_interviews
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

        json.dump(
            output,
            f,
            indent=2,
            ensure_ascii=False
        )


###################################################################
# Process interviews


total_interviews = len(data)

print("Total interviews:", total_interviews)
print("Already processed:", len(processed_ids))
print("=" * 60)


for interview_number, iv in enumerate(data, start=1):

    document_id = iv.get("document_id")

    print("\n" + "=" * 60)
    print(
        f"Interview {interview_number} of {total_interviews}: "
        f"{document_id}"
    )

    if document_id in processed_ids:

        print("Already processed. Skipping.")
        continue

    
    # Find matching eMFD scores
    

    score_row = emfd_lookup.get(document_id)

    if score_row is None:

        print("No eMFD scores found. Skipping.")

        skipped_interviews.append({
            "document_id": document_id,
            "reason": "No matching eMFD score row"
        })

        save_progress()
        continue

    # Extract virtue scores
    virtue_scores = {}

    for key, value in score_row.items():

        if key.endswith(".virtue") and value is not None:

            try:
                virtue_scores[key] = float(value)

            except (ValueError, TypeError):
                continue

    # Skip if no usable virtue scores exist
    if not virtue_scores:

        print("No usable virtue scores found. Skipping.")

        skipped_interviews.append({
            "document_id": document_id,
            "reason": "No usable virtue scores"
        })

        save_progress()
        continue

    # Find highest virtue foundation
    highest_column = max(
        virtue_scores,
        key=virtue_scores.get
    )

    highest_foundation = highest_column.replace(
        ".virtue", ""
    )

    highest_score = virtue_scores[highest_column]

    print("Highest foundation:", highest_foundation)
    print("Highest virtue score:", highest_score)

    # Combine all interview answers

    answers = [
        qa.get("answer", "").strip()
        for qa in iv.get("qa_pairs", [])
        if qa.get("answer", "").strip()
    ]

    combined_text = "\n\n".join(answers)

    if not combined_text.strip():

        print("No interview answers found. Skipping.")

        skipped_interviews.append({
            "document_id": document_id,
            "reason": "No interview answers"
        })

        save_progress()
        continue

    print("Number of answers:", len(answers))
    print("Combined text length:", len(combined_text))

    # Split into chunks

    chunks = split_text(
        combined_text,
        CHUNK_SIZE,
        CHUNK_OVERLAP
    )

    print("Number of chunks:", len(chunks))

    # Process chunks with Qwen

    all_evidence = []
    failed_chunks = []

    for chunk in chunks:

        chunk_index = chunk["chunk_index"]
        chunk_text = chunk["text"]

        print(
            f"Processing chunk {chunk_index + 1} "
            f"of {len(chunks)}"
        )

        try:

            result = find_evidence(
                chunk_text,
                highest_foundation
            )

            for item in result.get("evidence", []):

                quote = item.get("quote", "").strip()

                if not quote:
                    continue

                # Validate quote against original chunk
                verified = (
                    normalize_text(quote)
                    in normalize_text(chunk_text)
                )

                evidence_record = {
                    "chunk_index": chunk_index,
                    "quote": quote,
                    "interpretation": item.get(
                        "interpretation", ""
                    ),
                    "relation": item.get(
                        "relation", ""
                    ),
                    "quote_verified": verified
                }

                all_evidence.append(evidence_record)

                print("\nEvidence found:")
                print("Quote:", quote)
                print("Verified:", verified)

        except Exception as e:

            print("Error processing chunk:", e)

            failed_chunks.append({
                "chunk_index": chunk_index,
                "error": str(e)
            })

    # Remove duplicate evidence

    unique_evidence = []
    seen_quotes = set()

    for item in all_evidence:

        normalized_quote = normalize_text(item["quote"])

        if normalized_quote not in seen_quotes:

            seen_quotes.add(normalized_quote)
            unique_evidence.append(item)

    # Create interview result

    verified_count = sum(
        1 for item in unique_evidence
        if item["quote_verified"]
    )

    interview_output = {
        "document_id": document_id,
        "model": MODEL,
        "analysis_method": "combined_answers",
        "highest_virtue_foundation": highest_foundation,
        "highest_virtue_score": highest_score,
        "all_virtue_scores": virtue_scores,
        "answer_count": len(answers),
        "combined_text_length": len(combined_text),
        "chunk_count": len(chunks),
        "evidence_count": len(unique_evidence),
        "verified_evidence_count": verified_count,
        "failed_chunks": failed_chunks,
        "evidence": unique_evidence
    }

    processed_interviews.append(interview_output)
    processed_ids.add(document_id)

    # Save after every interview
    save_progress()

    print("\nINTERVIEW COMPLETE")
    print("Evidence found:", len(unique_evidence))
    print("Verified quotes:", verified_count)
    print("Failed chunks:", len(failed_chunks))
    print("Progress saved.")

####################################################
# Final summary

total_evidence = sum(
    item["evidence_count"]
    for item in processed_interviews
)

total_verified = sum(
    item["verified_evidence_count"]
    for item in processed_interviews
)

print("\n" + "=" * 60)
print("ALL INTERVIEWS COMPLETE")
print("=" * 60)

print("Total interviews in dataset:", total_interviews)
print("Processed interviews:", len(processed_interviews))
print("Skipped interviews:", len(skipped_interviews))
print("Total evidence excerpts:", total_evidence)
print("Total verified quotes:", total_verified)
print("Output:", OUTPUT_FILE)

save_progress()
