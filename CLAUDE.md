# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A learning project: one smolagents `CodeAgent` in `src/app.py`, plus the owner's Q&A study notes in `NOTES.md`.

## Commands

Python 3.12, Windows. Call the venv's Python directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe src\app.py
```

Running the app needs `GEMINI_API_KEY` in `.env`. It makes real Gemini calls (free tier, with usage limits) and real web searches.

There are no tests, linter or build step yet.

## How the agent works

- **Model:** `LiteLLMModel` connects the agent to Gemini. To switch provider, change the `model_id` string (`"provider/model"`) and the API key in `.env`.
- **Setup order:** `init_agent()` creates the agent with `tools=[]`, then `add_tools()` sets the tools, then `run_agent()` runs the prompt.
- **`add_tools()` replaces, it does not add.** It builds a new `agent.tools` dict and keeps only `final_answer` from the old one. A second call drops the tools from the first call. `final_answer` must stay, because the model uses it to end the loop.
- **`suggest_menu` has no `self` on purpose.** It is inside the class, but `@tool` turns it into a tool object, and `@tool` fails on an untyped `self`. Its docstring and type hints are what the model reads to choose arguments.
- **`shorten_old_steps()`** is a step callback that saves tokens. After each step it cuts the observations of older steps to `MAX_CHARS` and leaves the newest `KEEP_LAST` steps complete.
- **Code execution:** no `executor_type` is set, so smolagents uses `"local"`. The Python code that the model writes runs on this machine, not in a separate sandbox.

## NOTES.md

Notes are numbered `Q1`, `Q2`, ... with an `**A:**` answer in simple English. Claims about smolagents internals were checked against the pinned version (1.26), so check them again if the version changes.
