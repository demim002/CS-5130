
import os
import json
import pandas as pd
from emfdscore.scoring import score_docs

INPUT_FILE = "data/interview_dataset.json"
OUTPUT_FILE = "data/analysis/emfd_interview_scores.json"
SKIPPED_FILE = "data/analysis/skipped_interviews.json"

MAX_LENGTH = 1_000_000

# Load all interviews
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Loaded interviews:", len(data))

document_ids = []
interview_texts = []
skipped_interviews = []

# Prepare interview texts
for iv in data:
    document_id = iv["document_id"]

    answers = " ".join(
        qa["answer"].strip()
        for qa in iv.get("qa_pairs", [])
        if qa.get("answer", "").strip()
    )

    # Skip interviews that exceed the character limit
    if len(answers) > MAX_LENGTH:
        skipped_interviews.append({
            "document_id": document_id,
            "character_count": len(answers)
        })
        continue

    document_ids.append(document_id)
    interview_texts.append(answers)

print("Interviews to score:", len(interview_texts))
print("Interviews skipped:", len(skipped_interviews))

# Score remaining interviews
df = pd.DataFrame({"text": interview_texts})

scores = score_docs(
    df,
    dic_type="emfd",
    prob_map="single",
    score_type="bow",
    out_metrics="vice-virtue",
    num_docs=len(df)
)

# Add document IDs
scores.insert(0, "document_id", document_ids)

# Create output folder
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

# Save scores
scores.to_json(
    OUTPUT_FILE,
    orient="records",
    indent=2
)

# Save skipped interviews
with open(SKIPPED_FILE, "w", encoding="utf-8") as file:
    json.dump(skipped_interviews, file, indent=2)

print("\nScoring complete!")
print("Scores saved to:", OUTPUT_FILE)
print("Skipped interviews saved to:", SKIPPED_FILE)
