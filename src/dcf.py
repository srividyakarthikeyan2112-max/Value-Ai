import numpy as np
import pandas as pd


def run_dcf_analysis(metrics: dict, revenue_growth: float, wacc: float, terminal_growth: float, projection_years: int) -> dict:
    financials = metrics.get('financials')
    if financials is None or financials.empty:
        raise ValueError('No financials available')

    latest = financials.iloc[0]
    revenue = float(latest.get('Total Revenue', 0) or 0)
    cfo = float(latest.get('Total Cash From Operating Activities', 0) or 0)
    capex = float(latest.get('Capital Expenditures', 0) or 0)

    if revenue <= 0:
        raise ValueError('Invalid revenue data')

    fcff = cfo + capex
    growth = revenue_growth / 100.0
    discount_rate = wacc / 100.0
    terminal_rate = terminal_growth / 100.0

    forecast_rows = []
    free_cash_flow = revenue * (1 + growth)
    for year in range(1, projection_years + 1):
        projected_revenue = revenue * ((1 + growth) ** year)
        projected_fcf = projected_revenue * (1 - 0.3)  # simplified margin assumption
        discounted_value = projected_fcf / ((1 + discount_rate) ** year)
        forecast_rows.append({
            'year': year,
            'projected_revenue': projected_revenue,
            'projected_fcf': projected_fcf,
            'discounted_value': discounted_value,
        })

    terminal_value = forecast_rows[-1]['projected_fcf'] * (1 + terminal_rate) / (discount_rate - terminal_rate)
    enterprise_value = sum(row['discounted_value'] for row in forecast_rows) + terminal_value / ((1 + discount_rate) ** projection_years)
    intrinsic_value_per_share = enterprise_value / 10_000_000_000  # placeholder share count
    upside_pct = ((intrinsic_value_per_share / 100) - 1) * 100

    return {
        'intrinsic_value_per_share': intrinsic_value_per_share,
        'upside_pct': upside_pct,
        'forecast': pd.DataFrame(forecast_rows),
    }
