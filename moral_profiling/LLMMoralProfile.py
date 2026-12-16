
import json
import os
import ollama


################################################################
# Settings

MODEL = "qwen3.5:4b"

INPUT_FILE = "data/analysis/moral_quote_support.json"
OUTPUT_FILE = "data/analysis/moral_profile.json"

MAX_INTERVIEWS = 100


#############################################################################
# Load data

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

interviews = data.get("processed_interviews", [])


#####################################################################################
# Load previous results 

if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        output_data = json.load(f)

    results = output_data.get("interviews", [])

else:
    results = []


completed_ids = {
    item["document_id"]
    for item in results
}


############################################################################
# System prompt

SYSTEM_PROMPT = """
You are analyzing moral reasoning in diplomatic interviews.

You will receive a collection of interpretations generated from
individual interview quotations.

Your task is to synthesize these interpretations into:

1. A concise moral summary describing the overall moral reasoning
   expressed in the interview.

2. A list of distinct recurring reasoning patterns.

The moral summary should describe the main ideas and values reflected
in the interpretations.

Reasoning patterns should identify different ways the interviewee
justifies, evaluates, or explains decisions and actions.

Requirements:

- Use only the supplied interpretations.
- Do not invent information.
- Do not simply repeat the highest moral foundation.
- Identify meaningful patterns rather than repeating similar ideas.
- Keep the summary to approximately 2-4 sentences.
- Provide approximately 2-5 reasoning patterns.
- Keep each reasoning pattern concise.

Return valid JSON using exactly these fields:

{
    "moral_summary": "string",
    "reasoning_patterns": [
        "string"
    ]
}

Do not include any additional fields or text outside the JSON.
"""


########################################################################################
# Process interviews

new_count = 0

for interview in interviews:

    document_id = interview.get("document_id")

    # Skip already processed interviews
    if document_id in completed_ids:
        continue

    if new_count >= MAX_INTERVIEWS:
        break

    evidence = interview.get("evidence", [])

    if not evidence:
        print(f"Skipping {document_id}: no evidence")
        continue

    # Extract interpretations only
    interpretations = [
        item.get("interpretation", "")
        for item in evidence
        if item.get("interpretation")
    ]

    if not interpretations:
        print(f"Skipping {document_id}: no interpretations")
        continue

    foundation = interview.get("highest_virtue_foundation")
    foundation_score = interview.get("highest_virtue_score")

    user_prompt = f"""
Analyze the following interview interpretations.

Document ID: {document_id}

Highest virtue foundation: {foundation}

Highest virtue score: {foundation_score}

Interpretations:

{json.dumps(interpretations, indent=2, ensure_ascii=False)}

Create a concise moral summary and identify the recurring
reasoning patterns.

Return JSON only.
"""

    print(f"\nProcessing {document_id}...")

    try:

        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            format={
                "type": "object",
                "properties": {
                    "moral_summary": {
                        "type": "string"
                    },
                    "reasoning_patterns": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        }
                    }
                },
                "required": [
                    "moral_summary",
                    "reasoning_patterns"
                ],
                "additionalProperties": False
            },
            think=False,
            options={
                "temperature": 0
            }
        )

        profile = json.loads(
            response["message"]["content"]
        )

        # Save the simplified result
        result = {
            "document_id": document_id,
            "highest_virtue_foundation": foundation,
            "highest_virtue_score": foundation_score,
            "moral_summary": profile["moral_summary"],
            "reasoning_patterns": profile["reasoning_patterns"]
        }

        results.append(result)
        completed_ids.add(document_id)
        new_count += 1

        print("Completed!")
        print(f"Summary: {profile['moral_summary']}")

        print("Patterns:")
        for pattern in profile["reasoning_patterns"]:
            print(f"- {pattern}")

    except Exception as e:

        print(f"Error processing {document_id}: {e}")

    # Save after every interview
    output_data = {
        "model": MODEL,
        "processed_count": len(results),
        "interviews": results
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            output_data,
            f,
            indent=2,
            ensure_ascii=False
        )


#########################################################################
# Finished summary

print("\nProcessing finished!")
print(f"New interviews processed: {new_count}")
print(f"Total interviews saved: {len(results)}")
print(f"Output: {OUTPUT_FILE}")
