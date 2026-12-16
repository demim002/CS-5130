import re


'''
use markers TABLE OF CONTENTS , INTERVIEW, and END OF INTERVIEW to extract content
'''
def find_marker(lines, marker):

    # iterate line by line to get the target marker
    for i, line in enumerate(lines):

        if line.strip().upper() == marker:
            return i

    return -1


'''
split the section into 3 parts, interview date, background, and interview conversations
'''
def extract_sections(pages):

    # combine all pages while preserving line breaks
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
        raise ValueError("'INTERVIEW' marker and 'Q:' marker not found")

    # find headers
    header_lines = (
        lines[:toc_index] if toc_index != -1 else lines[:interview_index]
    )

    # get the background of interviewee
    if toc_index != -1 and toc_index < interview_index:
        profile_lines = lines[toc_index + 1:interview_index]
    else:
        profile_lines = []

    # extract interview Q&As
    interview_lines = lines[interview_index + 1:end_index]

    return {
        "header": "\n".join(header_lines).strip(),
        "profile": "\n".join(profile_lines).strip(),
        "interview": "\n".join(interview_lines).strip()
    }
