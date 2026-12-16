import re



'''
Extract the interview date (the only INFO we need in the header [above TABLE OF CONTENTS])
'''
def extract_interview_date(header_text):

    match = re.search(
        r"(?:Initial\s+)?interview\s+date\s*:\s*(.+)",
        header_text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    return ""
