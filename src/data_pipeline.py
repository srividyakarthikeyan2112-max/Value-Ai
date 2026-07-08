from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text

DB_PATH = Path(__file__).resolve().parent.parent / 'valuai.db'


@dataclass
class Company:
    ticker: str
    name: str
    industry: str
    sector: str
    price: float
    market_cap: Optional[float] = None


def fetch_company_data(ticker: str) -> Optional[Company]:
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        if not info:
            return None
        return Company(
            ticker=ticker.upper(),
            name=info.get('longName', ticker),
            industry=info.get('industry', 'N/A'),
            sector=info.get('sector', 'N/A'),
            price=float(info.get('currentPrice', 0.0) or 0.0),
            market_cap=float(info.get('marketCap', 0.0) or 0.0),
        )
    except Exception:
        return None


def build_database(company: Company) -> None:
    engine = create_engine(f'sqlite:///{DB_PATH}')
    with engine.begin() as conn:
        conn.execute(text('CREATE TABLE IF NOT EXISTS companies (ticker TEXT PRIMARY KEY, name TEXT, industry TEXT, sector TEXT, price REAL, market_cap REAL)'))
        conn.execute(text('DELETE FROM companies WHERE ticker = :ticker'), {'ticker': company.ticker})
        conn.execute(
            text('INSERT INTO companies (ticker, name, industry, sector, price, market_cap) VALUES (:ticker, :name, :industry, :sector, :price, :market_cap)'),
            {
                'ticker': company.ticker,
                'name': company.name,
                'industry': company.industry,
                'sector': company.sector,
                'price': company.price,
                'market_cap': company.market_cap,
            },
        )

        stock = yf.Ticker(company.ticker)
        hist = stock.history(period='5y')
        if not hist.empty:
            hist.reset_index(inplace=True)
            hist = hist[['Date', 'Close']].rename(columns={'Date': 'date', 'Close': 'close'})
            hist.to_sql('prices', conn, if_exists='replace', index=False)

        financials = stock.financials.transpose()
        if not financials.empty:
            financials.to_sql('financials', conn, if_exists='replace', index=True)


def load_company_metrics(ticker: str) -> dict:
    engine = create_engine(f'sqlite:///{DB_PATH}')
    with engine.connect() as conn:
        company_row = conn.execute(text('SELECT * FROM companies WHERE ticker = :ticker'), {'ticker': ticker.upper()}).fetchone()
        prices_df = pd.read_sql_query('SELECT * FROM prices', conn)
        financials_df = pd.read_sql_query('SELECT * FROM financials', conn)

    if company_row is None:
        return {}

    return {
        'company': company_row,
        'prices': prices_df,
        'financials': financials_df,
    }
