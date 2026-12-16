from src.LLM.qwen import device, load_qwen
from src.LLM.build_prompt import build_prompt
import torch



'''
generate LLM answer with model 'Qwen/Qwen3-1.7B' at local
'''
def generate_answer(question, hits):

    tokenizer, llm = load_qwen()

    # Build context from retrieved interviews
    messages = build_prompt(question, hits)

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    ).to(device)

    with torch.inference_mode():
        outputs = llm.generate(
            **inputs,
            max_new_tokens=500,
            do_sample=False
        )

    generated_ids = outputs[0][inputs.input_ids.shape[1]:]

    answer = tokenizer.decode(
        generated_ids,
        skip_special_tokens=True
    )

    return answer
