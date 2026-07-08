# ValuAI

ValuAI is a Streamlit-based explainable company valuation app that pulls company financial data, stores it in SQLite, and runs a simple DCF analysis.

## Features
- Fetch company metadata from Yahoo Finance
- Store company, price, and financial data in SQLite
- Run a simple DCF valuation workflow
- Provide a local web dashboard via Streamlit

## Setup
```bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

## Notes
- No secrets are committed. Keep any sensitive configuration in environment variables or local secrets files.
