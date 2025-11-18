"""
Module to fetch S&P 500 companies and their financial data from Yahoo Finance
"""
import yfinance as yf
import pandas as pd
import requests
from bs4 import BeautifulSoup
from io import StringIO
import time

def get_sp500_tickers():
    """Fetch list of S&P 500 ticker symbols"""
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    
    try:
        # Fetch with proper headers to avoid 403 errors
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Use pandas read_html with the HTML content wrapped in StringIO
        tables = pd.read_html(StringIO(response.text))
        # The second table (index 1) is the S&P 500 constituents
        if len(tables) < 2:
            raise ValueError("S&P 500 table not found on Wikipedia page")
        df = tables[1]  # Second table is the main constituents table
        
        # Column names are: 'Symbol', 'Security', 'GICS Sector', 'GICS Sub-Industry', etc.
        ticker_col = 'Symbol'
        sector_col = 'GICS Sector'
        
        # Extract and clean tickers
        tickers = df[ticker_col].astype(str).str.strip()
        # Replace dots with hyphens for Yahoo Finance
        tickers = tickers.str.replace('.', '-', regex=False)
        
        # Extract sectors
        sectors = df[sector_col].astype(str).str.strip()
        
        result_df = pd.DataFrame({
            'Ticker': tickers,
            'Sector': sectors
        })
        
        # Remove any rows with invalid tickers
        result_df = result_df[result_df['Ticker'].str.len() > 0]
        result_df = result_df[result_df['Ticker'] != 'nan']
        result_df = result_df[result_df['Ticker'] != 'Symbol']  # Remove header if present
        
        return result_df
        
    except Exception as e:
        print(f"Error fetching S&P 500 list: {str(e)}")
        # Fallback: return a small sample for testing
        return pd.DataFrame({
            'Ticker': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'],
            'Sector': ['Technology', 'Technology', 'Technology', 'Consumer Cyclical', 'Technology']
        })

def fetch_company_data(ticker, max_retries=3):
    """Fetch financial data for a single company"""
    for attempt in range(max_retries):
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Get key metrics
            data = {
                'Ticker': ticker,
                'Company Name': info.get('longName', ticker),
                'Sector': info.get('sector', 'Unknown'),
                'Industry': info.get('industry', 'Unknown'),
                'Market Cap': info.get('marketCap', None),
                'Current Price': info.get('currentPrice', info.get('regularMarketPrice', None)),
                'PE Ratio': info.get('trailingPE', None),
                'Forward PE': info.get('forwardPE', None),
                'PEG Ratio': info.get('pegRatio', None),
                'Price to Book': info.get('priceToBook', None),
                'Price to Sales': info.get('priceToSalesTrailing12Months', None),
                'EV to EBITDA': info.get('enterpriseToEbitda', None),
                'Revenue Growth': info.get('revenueGrowth', None),
                'Earnings Growth': info.get('earningsQuarterlyGrowth', None),
                'Profit Margins': info.get('profitMargins', None),
                'ROE': info.get('returnOnEquity', None),
                'Dividend Yield': info.get('dividendYield', None),
                '52 Week High': info.get('fiftyTwoWeekHigh', None),
                '52 Week Low': info.get('fiftyTwoWeekLow', None),
            }
            
            # Calculate DCF estimate (simplified - using analyst target price as proxy)
            target_price = info.get('targetMeanPrice', None)
            if target_price and data['Current Price']:
                data['DCF Upside'] = ((target_price - data['Current Price']) / data['Current Price']) * 100
            else:
                data['DCF Upside'] = None
            
            return data
            
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)  # Wait before retry
                continue
            else:
                print(f"Error fetching data for {ticker}: {str(e)}")
                return None

def fetch_all_companies_data(limit=None):
    """Fetch data for all S&P 500 companies"""
    print("Fetching S&P 500 company list...")
    sp500_df = get_sp500_tickers()
    
    if limit:
        sp500_df = sp500_df.head(limit)
    
    print(f"Fetching financial data for {len(sp500_df)} companies...")
    all_data = []
    
    for idx, row in sp500_df.iterrows():
        ticker = row['Ticker']
        print(f"Processing {ticker} ({idx + 1}/{len(sp500_df)})...")
        
        data = fetch_company_data(ticker)
        if data:
            # Add sector from Wikipedia if not in Yahoo data
            if data.get('Sector') == 'Unknown':
                data['Sector'] = row['Sector']
            all_data.append(data)
        
        # Rate limiting to avoid being blocked
        time.sleep(0.1)
    
    return pd.DataFrame(all_data)

