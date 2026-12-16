import re


'''
We'll use the exact markers TABLE OF CONTENTS , INTERVIEW, and END OF INTERVIEW.
'''
def find_marker(lines, marker):

    for i, line in enumerate(lines):

        if line.strip().upper() == marker:
            return i

    return -1


'''
split the section into 3 parts, interview date, background, and interviews conversation
'''
def extract_sections(pages):

    # Combine all pages while preserving line breaks
    full_text = "\n".join(
        page["text"] for page in pages
    )

    lines = full_text.splitlines()

    toc_index = find_marker(lines, "TABLE OF CONTENTS")
    interview_index = find_marker(lines, "INTERVIEW")
    end_index = find_marker(lines, "END OF INTERVIEW")

    
    # If INTERVIEW marker is missing, use the first Q: as fallback
    if interview_index == -1:
        for i, line in enumerate(lines):
            if re.match(r"^\s*\??\s*Q\s*:", line, re.IGNORECASE):
                interview_index = i
                break

    if interview_index == -1:
        raise ValueError("Interview markers and Q: marker not found")

    # Header and policy
    header_lines = (
        lines[:toc_index] if toc_index != -1 else lines[:interview_index]
    )

    # Profile / background
    if toc_index != -1 and toc_index < interview_index:
        profile_lines = lines[toc_index + 1:interview_index]
    else:
        profile_lines = []

    # Actual interview
    interview_lines = lines[interview_index + 1:end_index]

    return {
        "header": "\n".join(header_lines).strip(),
        "profile": "\n".join(profile_lines).strip(),
        "interview": "\n".join(interview_lines).strip()
    }
