# One small helper: send a prompt to Claude and get the text back.
#
# Two ways to reach Claude (set LLM_BACKEND):
#   "sdk"   (default)  the Claude Agent SDK with no tools, the same login the harness agent uses
#   "files"            the prompt is saved to outputs/llm_calls/<name>.prompt.md and the answer is read from
#                      outputs/llm_calls/<name>.answer.md. Claude in the app (the chat) writes the answers. If an answer
#                      is not there yet, the run stops with NeedAnswers; run it again once the answers are written.
#                      Steps whose answers already exist are not asked again.
# Both ways save every prompt and answer in outputs/llm_calls/, so a rerun reuses them (delete a file to ask again).
# A prompt can carry images (the chart step shows Claude the chart it just drew).
import asyncio
import base64
import hashlib
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

import paths

MODEL = os.environ.get("LLM_MODEL", "claude-sonnet-5-5")  
BACKEND = os.environ.get("LLM_BACKEND", "sdk")           
CALLS = paths.LLM_CALLS                                   
DEFAULT_SYSTEM = "You are a careful financial analyst."
JSON_ONLY = "\n\nAnswer with JSON only, no other text."


class NeedAnswers(Exception):
    # files mode: some prompts were saved and still need their answers
    pass


def ask_sdk(prompt, system, images=()):
    # one call through the Claude Agent SDK with no tools: just the prompt (and images) in, text out
    from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query

    async def user_message():
        # one user message: the text, then each image
        content = [{"type": "text", "text": prompt}] + [
            {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                         "data": base64.b64encode(open(path, "rb").read()).decode()}}
            for path in images]
        yield {"type": "user", "message": {"role": "user", "content": content}, "parent_tool_use_id": None}

    async def run():
        options = ClaudeAgentOptions(system_prompt=system, model=MODEL, tools=[], allowed_tools=[],
                                     setting_sources=[], max_turns=1)
        parts = []
        async for message in query(prompt=user_message() if images else prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        parts.append(block.text)
        return "".join(parts)

    return asyncio.run(run())


def ask_codex(prompt, system, images=()):
    # LLM_BACKEND=codex: one plain call through the Codex Python SDK (e.g. LLM_MODEL=gpt-6.1-sol), used as a second,
    # independent judge. Our system line replaces Codex's own instructions; read-only, nothing saved, and a clean Codex
    from openai_codex import ApprovalMode, Codex, CodexConfig, LocalImageInput, Sandbox, TextInput
    home = os.path.join(os.path.dirname(CALLS), "codex_home")
    folder = os.path.join(home, "work")
    os.makedirs(folder, exist_ok=True)
    with Codex(CodexConfig(cwd=folder, env={**os.environ, "CODEX_HOME": home})) as codex:
        thread = codex.thread_start(model=MODEL, base_instructions=system, sandbox=Sandbox.read_only,
                                    approval_mode=ApprovalMode.deny_all, ephemeral=True, cwd=folder)
        result = thread.run([TextInput(prompt)] + [LocalImageInput(os.path.abspath(p)) for p in images],
                            effort=os.environ.get("CODEX_EFFORT", "medium"))
    return result.final_response or ""


def file_names(prompt, system, name, images=()):
    # the file name holds a hash of everything sent (and the model), so a changed prompt, image or model is asked again
    sent = (MODEL + system + prompt).encode() + b"".join(open(path, "rb").read() for path in images)
    key = hashlib.sha1(sent).hexdigest()[:10]
    base = os.path.join(CALLS, f"{name}_{key}")
    return base + ".prompt.md", base + ".answer.md"


def ask_many(prompts, system, name, images=()):
    # asks several prompts (images go with every prompt); answers already saved are reused.
    # In "files" mode all missing prompts are saved first, then the run stops once.
    os.makedirs(CALLS, exist_ok=True)
    files, todo = [], []
    for i, p in enumerate(prompts):
        prompt_file, answer_file = file_names(p, system, f"{name}_{i + 1}", images)
        files.append(answer_file)
        if not os.path.exists(answer_file):
            shown = "".join(f"\nIMAGE (look at it with the Read tool): {path}" for path in images)
            open(prompt_file, "w").write(f"SYSTEM: {system}\n{shown}\n\n{p}")
            todo.append((p, answer_file))
    if todo and BACKEND not in ("sdk", "codex"):
        raise NeedAnswers(f"{len(todo)} answers needed for {name} (see {CALLS})")

    def ask(job):
        # the answer is saved only once it has arrived and isn't empty, so a failed call is asked again next run
        p, answer_file = job
        answer = ask_codex(p, system, images) if BACKEND == "codex" else ask_sdk(p, system, images)
        if not answer.strip():
            raise RuntimeError(f"empty answer from {MODEL} for {os.path.basename(answer_file)}")
        open(answer_file, "w").write(answer)

    # the prompts don't depend on each other (one per filing), so up to 4 are asked at the same time
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(ask, todo))
    return [open(f).read() for f in files]


def read_json(answer):
    # the first JSON object in the answer; text after it (a second object, a note) is ignored
    start = answer.find("{")
    if start < 0:
        raise ValueError("the answer has no JSON:\n" + answer[:500])
    try:
        return json.JSONDecoder().raw_decode(answer[start:])[0]
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", answer, re.S)
        return json.loads(match.group(0))


# What the graph calls. name is the start of the saved file names, e.g. "<adsh>_assess"
def ask_llm(prompt, system=DEFAULT_SYSTEM, name="call", images=()):
    return ask_many([prompt], system, name, images)[0]


# the same, with "JSON only" added to the prompt and the JSON read from the answer
def ask_llm_for_json(prompt, system=DEFAULT_SYSTEM, name="call", images=()):
    return read_json(ask_llm(prompt + JSON_ONLY, system, name, images))


# several prompts at once (for example one per filing), each answer read as JSON
def ask_many_for_json(prompts, system=DEFAULT_SYSTEM, name="call"):
    return [read_json(a) for a in ask_many([p + JSON_ONLY for p in prompts], system, name)]
