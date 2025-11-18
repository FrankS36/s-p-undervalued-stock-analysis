# S&P 500 Valuation Analyzer

A simple Streamlit application to analyze S&P 500 companies and identify undervalued investment opportunities.

## Features

- Fetches real-time financial data for S&P 500 companies from Yahoo Finance
- Calculates multiple valuation metrics:
  - P/E Ratio (Price-to-Earnings)
  - P/B Ratio (Price-to-Book)
  - P/S Ratio (Price-to-Sales)
  - PEG Ratio (Price/Earnings to Growth)
  - EV/EBITDA (Enterprise Value to EBITDA)
  - DCF Upside (Discounted Cash Flow estimate)
- Compares companies against sector averages
- Identifies top 3 investment opportunities based on:
  - Undervaluation (70% weight)
  - Growth potential (30% weight)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

The app will open in your browser. Click "Fetch & Analyze Data" in the sidebar to start analyzing S&P 500 companies.

**Note:** Fetching data for all 500 companies can take 5-10 minutes. Use the "Limit number of companies" option in the sidebar for faster testing.

## How It Works

1. **Data Fetching**: Retrieves S&P 500 company list and financial data from Yahoo Finance
2. **Valuation Analysis**: Calculates valuation metrics and compares against sector averages
3. **Investment Scoring**: Combines valuation and growth metrics to rank opportunities
4. **Results Display**: Shows top opportunities and allows filtering/exploration of all companies

## Disclaimer

This is an MVP tool for educational purposes. Always conduct thorough research and consult with financial advisors before making investment decisions.

