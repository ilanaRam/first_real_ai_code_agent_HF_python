# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A learning project: two smolagents party-planner agents (a `CodeAgent` and a `ToolCallingAgent`), plus the owner's Q&A study notes in `NOTES.md`.

- `src/my_app.py`: the entry point. Loads `.env`, starts Langfuse, holds the model ids and the prompts.
- `src/my_agents.py`: the agent classes and their settings (`MAX_STEPS`, `MAX_CHARS`, ...).
- `src/my_tools.py`: the custom tools.

## Commands

Python 3.12, Windows. Call the venv's Python directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe src\my_app.py
```

To choose which agent runs, comment / uncomment `print_output(code_agent())` or `print_output(tool_calling_agent())` at the end of `my_app.py`.

`.env` needs `GEMINI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and `LANGFUSE_BASE_URL`. A run makes real Gemini calls (free tier, with usage limits) and real web searches, and sends traces to Langfuse.

There are no tests, linter or build step yet. To check the code without Gemini calls, set `LANGFUSE_TRACING_ENABLED=false`, import `my_app` and replace `MyBaseAgent.run_agent` with a fake.

## How the agents work

- **`MyBaseAgent` is an abstract class (`ABC`)** with the shared code. `init_agent()` creates the model and then calls `create_agent()`, the abstract method. Each child (`MyCodeAgent`, `MyToolCallAgent`) implements it and returns its own agent type, instructions and tools.
- **Tools** are passed to `tools=[...]` in each child's `create_agent()`. smolagents adds `final_answer` by itself; the model uses it to end the loop, so do not replace the `agent.tools` dict later.
- **Custom tools:** `@tool` functions go in the list without `()`, `Tool` classes with `()`. The model reads the docstring and type hints (or `description` and `inputs`) to choose arguments.
- **Model:** `LiteLLMModel` connects to Gemini, with a timeout, retries and a backup model (`fallbacks`). To switch provider, change the model ids in `my_app.py` (`"provider/model"`) and the API key in `.env`.
- **Long errors in the output do not always mean a crash.** LiteLLM prints the full traceback of a failed attempt even when the backup model then succeeds. `CodeAgent` with Gemini has failed this way with `MALFORMED_FUNCTION_CALL`. Check whether the next step starts.
- **`shorten_old_steps()`** is a step callback that saves tokens. After each step it cuts the observations of older steps to `MAX_CHARS` and leaves the newest `KEEP_LAST` steps complete. `CodeAgent` can keep full results in Python variables; `ToolCallingAgent` cannot, so for it the cut text is lost.
- **Telemetry:** `load_dotenv()` must run before `get_client()`, because Langfuse reads its keys from the environment. `langfuse.flush()` is in `finally`, so the data is sent even if a run fails.
- **Code execution:** `MyCodeAgent` sets no `executor_type`, so smolagents uses `"local"`. The Python code that the model writes runs on this machine, not in a separate sandbox. `MyToolCallAgent` only calls tools.

## NOTES.md

Notes are numbered `Q1`, `Q2`, ... with an `**A:**` answer in simple English. Claims about smolagents internals were checked against the pinned version (1.26), so check them again if the version changes.
