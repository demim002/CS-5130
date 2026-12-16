import re




'''
Extract the interview pairs
'''
def extract_qa_pairs(interview_text):

    lines = interview_text.splitlines()
    
    messages = []

    current_speaker = None
    current_text = []

    speaker_pattern = re.compile(
        r"^\s*(Q|INTERVIEWEE)\s*:\s*(.*)$",
        re.IGNORECASE
    )

    def save_message():

        nonlocal current_speaker, current_text

        if current_speaker and current_text:

            messages.append({
                "speaker": current_speaker,
                "text": "\n".join(current_text).strip()
            })

        current_speaker = None
        current_text = []

    for line in lines:

        match = speaker_pattern.match(line)

        if match:

            save_message()

            current_speaker = match.group(1).upper()
            current_text = [match.group(2)]

        elif current_speaker:

            current_text.append(line)

    save_message()

    # Pair questions with answers
    qa_pairs = []

    pending_question = None
    qnum = 1
    for message in messages:

        if message["speaker"] == "Q":

            # Preserve an unanswered question rather than losing it
            if pending_question:
                qa_pairs.append({
                    "question_number": qnum,
                    "question": pending_question,
                    "answer": ""
                })
                qnum += 1
            
            pending_question = message["text"]

        elif message["speaker"] == "INTERVIEWEE":

            if pending_question:

                qa_pairs.append({
                    "question_number": qnum,
                    "question": pending_question,
                    "answer": message["text"]
                })
                qnum += 1
                pending_question = None

    # Preserve the last question if it has no answer
    if pending_question:
        qa_pairs.append({
            "question_number": qnum,
            "question": pending_question,
            "answer": ""
        })
    return qa_pairs
