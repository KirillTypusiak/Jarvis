import time
from llm.models import LLMResponse


def print_stats(response: LLMResponse, label, started):
    elapsed = time.perf_counter() - started

    print("\n--- LLM STATS ---")
    print("provider:", response.provider)
    print("model:", response.model)
    print("prompt_tokens:", response.prompt_tokens)
    print("completion_tokens:", response.completion_tokens)
    print("done_reason:", response.done_reason)

    print(f"\n{label}: {elapsed:.2f} сек.\n")