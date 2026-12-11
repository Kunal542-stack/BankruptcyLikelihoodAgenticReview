# Files mode helper: which cases can move forward (every saved prompt has its answer), and which prompts still need one.
import os

import paths

CALLS = paths.LLM_CALLS

if __name__ == "__main__":
    waiting = {}  # adsh -> the prompt files of that case that have no answer yet
    for prompt in (f for f in os.listdir(CALLS) if f.endswith(".prompt.md")):
        adsh = prompt.split("_")[0]
        waiting.setdefault(adsh, [])
        if not os.path.exists(os.path.join(CALLS, prompt.replace(".prompt.md", ".answer.md"))):
            waiting[adsh].append(prompt)
    print("READY", " ".join(sorted(a for a, w in waiting.items() if not w)))
    for adsh, prompts in sorted(waiting.items()):
        for prompt in prompts:
            print("NEEDS", prompt)
