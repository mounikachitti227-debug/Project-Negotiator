# Project Negotiator

An educational web app for practising employment negotiations. Users choose a scenario and recruiter personality, practise through chat, and review a negotiation report.

## Features

- Select a negotiation scenario and AI counterpart personality.
- Practise negotiation through chat.
- Review feedback on clarity, active listening, trade-off management, and outcome quality.
- Use Demo Mode without an API key. Demo replies and report scores are illustrative and do not evaluate the actual conversation.
- Use a compatible AI provider for live replies and transcript-based evaluation.

## Built with

- Python
- Streamlit
- JSON scenario data
- OpenAI-compatible API integration

## Run locally

In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address shown in the terminal.

## Live AI setup (optional)

Copy `.env.example` to `.env` and add your provider API key as `LLM_API_KEY`. Keep `.env` private and never upload it. API use may require paid credits; API billing is separate from a ChatGPT subscription.

## Main files

- `app.py` — Streamlit interface and negotiation flow.
- `evaluation.py` — negotiation report and evaluation logic.
- `llm_client.py` — API connection and request handling.
- `data/scenarios.json` — scenario data.
- `FR_PROGRESS.md` — functional requirements progress.
- `requirements.txt` — required Python packages.
