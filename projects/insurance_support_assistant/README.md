# Intelligent Insurance Support Assistant

A simple command-line assistant built with LangChain and Gemini. It analyzes a customer query in parallel, then writes a customer-friendly response. Coverage and claims decisions must be confirmed with the insurer. Classification confidence is a model estimate, not a calibrated probability.

## Setup (PowerShell)

Run these commands from this project folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `GOOGLE_API_KEY` to your Gemini API key. Optionally change `GEMINI_MODEL`. Never commit your `.env` file. Alternatively, create a Conda environment with `conda env create -f environment.yml`, then run `conda activate insurance-support`.

## Commands

```powershell
python -m app.main
```

Choose an option from the menu to answer a question, show its analysis, stream a response, or run the three example queries. The analysis option makes a separate analysis call before generating the response, so it uses additional API calls and the two analyses may differ. Streaming starts after the parallel analysis finishes; `flush=True` only controls terminal buffering. Batch results report failures for individual queries. API access and a model supporting structured output are required.

The service accepts optional LangChain message objects as `history` in `invoke` and `stream`. The caller owns and separates each customer's history; no conversations are stored by this application. All model and parsing failures are surfaced as errors instead of generating a fallback answer.
