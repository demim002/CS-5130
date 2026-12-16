import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen3-1.7B"

device = "mps" if torch.backends.mps.is_available() else "cpu"

tokenizer = None
llm = None


'''
loading 'Qwen/Qwen3-1.7B' to local computer
'''
def load_qwen():

    global tokenizer, llm

    if llm is not None and tokenizer is not None:
        return tokenizer, llm

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    llm = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        dtype=torch.float16 if device == "mps" else torch.float32,
        low_cpu_mem_usage=True
    ).to(device)

    llm.eval()

    print("Qwen loaded successfully!\n")

    return tokenizer, llm



