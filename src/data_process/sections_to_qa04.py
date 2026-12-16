import re



'''
Extract the interview Q&A pairs
'''
def extract_qa_pairs(interview_text):

    # split all message into line by line text
    lines = interview_text.splitlines()

    # define message container
    messages = []

    current_speaker = None
    current_text = []

    # Q stands for questions, INTERVIEWEE for answer
    speaker_pattern = re.compile(
        r"^\s*(Q|INTERVIEWEE)\s*:\s*(.*)$",
        re.IGNORECASE
    )

    def save_message():

        nonlocal current_speaker, current_text

        # save the current speaker and message
        if current_speaker and current_text:
            messages.append({
                "speaker": current_speaker,
                "text": "\n".join(current_text).strip()
            })

        current_speaker = None
        current_text = []

    # iterate all lines when match the question or answer then save content and marker speaker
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

        # question situation
        if message["speaker"] == "Q":

            # preserve an unanswered question rather than losing it
            if pending_question:
                qa_pairs.append({
                    "question_number": qnum,
                    "question": pending_question,
                    "answer": ""
                })
                qnum += 1
            
            pending_question = message["text"]

        # answer situation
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
