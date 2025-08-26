Code-Rev CLI
============

Code-Rev CLI is a small Typer-based tool that reviews code files using AI providers (Google Gemini and Anthropic Claude) and prints concise, actionable feedback in a styled terminal UI.

What it does
------------
- Reviews a single file and suggests fixes (including syntax issues)
- Lets you send an ad‑hoc prompt to the model
- Diagnoses configuration/connectivity

Prerequisites
-------------
- Python 3.9+
- Dependencies from `requirements.txt`
- An API key for your chosen provider:
  - Google Generative AI (`GOOGLE_API_KEY`) for Gemini
  - Anthropic (`ANTHROPIC_API_KEY`) for Claude

Install
-------
```
pip install -r requirements.txt
```

Configure
---------
Create a `.env` file in the project root. Pick ONE provider.

Gemini:
```
AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-pro
GOOGLE_API_KEY=your_google_key
```

Claude:
```
AI_PROVIDER=claude
AI_MODEL=claude-3-5-sonnet-20240620
ANTHROPIC_API_KEY=your_anthropic_key
```

Notes:
- `AI_MODEL` is taken as-is from env. Set it to an exact model string for your provider.
- Shell exports override `.env` values for the current session.

Usage
-----
Show help:
```
python -m coderev.cli --help
```

Review a file (language inferred by extension; override with `--lang`):
```
python -m coderev.cli review path/to/file --lang python
```

Ask the model a custom question:
```
python -m coderev.cli ask "Say hello in one sentence"
```

Diagnose configuration/connectivity:
```
python -m coderev.cli diagnose
```

Troubleshooting:
- If Diagnose shows `Provider: gemini` but your model looks like a Claude model (or vice versa), your shell probably exported a different `AI_PROVIDER`. You can override for one command: `AI_PROVIDER=claude python -m coderev.cli diagnose`.
- 404 errors like "model is not found" mean the model string doesn't exist for that provider or API version. Pick a valid model.
- Billing/credit errors from providers will surface in Diagnose and Review.

Optional console script (after packaging/installation via pyproject):
```
coderev --help
```

Modules/libraries used
----------------------
- Typer (CLI)
- python-dotenv (env loading)
- google-generativeai (Gemini client)
- anthropic (Claude client)
- rich (styled console output)


Project modules
---------------
- `coderev/cli.py`: command routing and subcommands
- `coderev/commands/review.py`: file review command
- `coderev/services/ai.py`: AI calls and safe response extraction (Gemini/Claude)
- `coderev/utils/file_ops.py`: file reading
- `coderev/utils/output.py`: rich-styled output helpers
- `coderev/utils/lang.py`: language inference from filename
- `coderev/config.py`: env/config loader

 
