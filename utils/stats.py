import time

def print_stats(response, label, started):
    print("\n--- OLLAMA STATS ---")
    print("prompt_eval_count:", response.prompt_eval_count)
    print("eval_count:", response.eval_count)
    print("done_reason:", response.done_reason)
    print(
        "prompt_eval_sec:",
        round(response.prompt_eval_duration / 1_000_000_000, 2)
    )
    print(
        "eval_sec:",
        round(response.eval_duration / 1_000_000_000, 2)
    )
    
    print(f"\n\n{label}: {time.perf_counter() - started:.2f} сек.\n\n")