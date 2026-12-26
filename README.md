# Course Assistant

An assistant for managing courses and assignments in natural language.
It uses Claude with tool calling, and keeps the data in JSON files.

## Setup

Requires Python 3.11 or newer.

1. Create a virtual environment and activate it.

   Windows:

   ```
   py -m venv .venv
   .venv\Scripts\activate
   ```

   Mac:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install the libraries:

   ```
   pip install -r requirements.txt
   ```

3. Create a file named `.env` in the project folder, with your Anthropic API key:

   ```
   ANTHROPIC_API_KEY=your-key-here
   ```

## Run

The agent. Type a request, or press Enter on an empty line to exit:

```
python agent.py
```

The manual tool calling loop (stage 2):

```
python manual_loop.py
```

The tools only, without an LLM:

```
python tools.py
```

## Files

- `tools.py` - the seven tools
- `manual_loop.py` - the manual loop with the Anthropic API
- `agent.py` - the LangChain agent
- `data/` - courses and assignments (`notes.json` is created when the first note is added)
- `submission.pdf` - the submission page

## Model

We used `claude-sonnet-5-6`, because `claude-sonnet-4-5` from the lesson is no longer available.
