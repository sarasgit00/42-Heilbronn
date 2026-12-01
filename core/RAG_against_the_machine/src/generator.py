import re
import sys
from typing import Any, Dict, List


def construct_augmented_prompt(
    question: str,
    top_chunks: List[Dict[str, Any]],
    max_context_chars: int = 8000,
) -> str:
    """
    Phase 3: Augmentation.
    Combines the best text chunks within token limits and the question
    into a single prompt.
    """
    context_block = ""
    i = 0
    while i < len(top_chunks):
        chunk_text = str(top_chunks[i].get("text", "")).strip()
        if chunk_text:
            remaining = max_context_chars - len(context_block)
            if remaining <= 0:
                break
            if len(chunk_text) > remaining:
                chunk_text = chunk_text[:remaining]
            context_block += chunk_text + "\n\n"
        i += 1

    if not context_block.strip():
        context_block = "No relevant context was retrieved.\n\n"

    # the strict instruction for the AI (the actual prompt)
    final_prompt = (
        "<|im_start|>system\n"
        "You are a helpful AI assistant. Answer the question concisely "
        "using ONLY the provided context.<|im_end|>\n"
        "<|im_start|>user\n"
        f"Context:\n{context_block}"
        f"Question: {question}<|im_end|>\n"
        "<|im_start|>assistant\n"
        "<think>\n\n</think>\n\n"
    )
    return final_prompt


def clean_generated_text(raw_output: str) -> str:
    """
    Removes optional reasoning tags and trims leading/trailing whitespace
    from the generated model response.
    """
    without_think = re.sub(
        r"<think>.*?</think>", "", raw_output, flags=re.DOTALL
    ).strip()
    if without_think:
        return without_think
    fallback = raw_output.replace("<think>", "").replace("</think>", "")
    return fallback.strip()


def generate_with_vllm(
    prompts_list: List[str], model_path: str = "Qwen/Qwen3-0.6B"
) -> List[str]:
    """
    Phase 4: Generation.
    Loads the local Hugging Face model (Qwen/Qwen3-0.6B by default) on CPU
    or CUDA and generates answers for the given prompts.
    """
    if len(prompts_list) == 0:
        return []

    print(
        f"\nLoading local LLM: {model_path} ...",
        file=sys.stderr,
    )

    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if device == "cuda" else torch.float32

        tokenizer = AutoTokenizer.from_pretrained(
            model_path, trust_remote_code=True
        )
        model: Any = AutoModelForCausalLM.from_pretrained(
            model_path,
            dtype=dtype,
            trust_remote_code=True,
        )
        model.to(device)
        model.eval()

        print(
            f"Generating answers for {len(prompts_list)} question(s) "
            f"on {device}...",
            file=sys.stderr,
        )

        generated_texts: List[str] = []
        with torch.inference_mode():
            for prompt in prompts_list:
                inputs = tokenizer(
                    prompt,
                    return_tensors="pt",
                    truncation=True,
                    max_length=3584,
                ).to(device)
                input_len = int(inputs["input_ids"].shape[1])
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=256,
                    do_sample=False,
                    pad_token_id=tokenizer.eos_token_id,
                )
                new_tokens = output_ids[0][input_len:]
                raw_text = str(
                    tokenizer.decode(new_tokens, skip_special_tokens=True)
                )
                generated_texts.append(clean_generated_text(raw_text))

        return generated_texts
    except Exception as err:
        print(f"Error during LLM generation: {err}", file=sys.stderr)
        return ["" for _ in prompts_list]
