"""
Module to analyze company valuations and identify investment opportunities
"""
import pandas as pd
import numpy as np

def calculate_valuation_score(row, sector_avg, sp500_avg):
    """
    Calculate a composite valuation score
    Lower score = more undervalued
    """
    scores = []
    
    # PE Ratio (lower is better)
    if pd.notna(row['PE Ratio']) and pd.notna(sector_avg.get('PE Ratio')):
        pe_score = (row['PE Ratio'] / sector_avg['PE Ratio']) - 1
        scores.append(('PE', pe_score))
    
    # Price to Book (lower is better)
    if pd.notna(row['Price to Book']) and pd.notna(sector_avg.get('Price to Book')):
        pb_score = (row['Price to Book'] / sector_avg['Price to Book']) - 1
        scores.append(('PB', pb_score))
    
    # Price to Sales (lower is better)
    if pd.notna(row['Price to Sales']) and pd.notna(sector_avg.get('Price to Sales')):
        ps_score = (row['Price to Sales'] / sector_avg['Price to Sales']) - 1
        scores.append(('PS', ps_score))
    
    # EV/EBITDA (lower is better)
    if pd.notna(row['EV to EBITDA']) and pd.notna(sector_avg.get('EV to EBITDA')):
        ev_score = (row['EV to EBITDA'] / sector_avg['EV to EBITDA']) - 1
        scores.append(('EV/EBITDA', ev_score))
    
    # PEG Ratio (lower is better, but should be positive)
    if pd.notna(row['PEG Ratio']) and pd.notna(sector_avg.get('PEG Ratio')):
        if row['PEG Ratio'] > 0 and sector_avg['PEG Ratio'] > 0:
            peg_score = (row['PEG Ratio'] / sector_avg['PEG Ratio']) - 1
            scores.append(('PEG', peg_score))
    
    # DCF Upside (higher is better, so we invert)
    if pd.notna(row['DCF Upside']):
        dcf_score = -row['DCF Upside'] / 100  # Negative because lower score = undervalued
        scores.append(('DCF', dcf_score))
    
    if not scores:
        return None, []
    
    # Average all scores
    avg_score = np.mean([s[1] for s in scores])
    return avg_score, scores

def calculate_growth_score(row):
    """
    Calculate growth potential score
    Higher score = better growth potential
    """
    growth_factors = []
    
    # Revenue Growth
    if pd.notna(row['Revenue Growth']):
        growth_factors.append(row['Revenue Growth'] * 100)
    
    # Earnings Growth
    if pd.notna(row['Earnings Growth']):
        growth_factors.append(row['Earnings Growth'] * 100)
    
    # ROE (Return on Equity)
    if pd.notna(row['ROE']):
        growth_factors.append(row['ROE'] * 100)
    
    if not growth_factors:
        return 0
    
    return np.mean(growth_factors)

def analyze_valuations(df):
    """Analyze all companies and calculate valuation metrics"""
    if df.empty:
        return df
    
    # Calculate sector averages
    sector_avgs = {}
    for sector in df['Sector'].unique():
        sector_df = df[df['Sector'] == sector]
        sector_avgs[sector] = {
            'PE Ratio': sector_df['PE Ratio'].median(),
            'Price to Book': sector_df['Price to Book'].median(),
            'Price to Sales': sector_df['Price to Sales'].median(),
            'EV to EBITDA': sector_df['EV to EBITDA'].median(),
            'PEG Ratio': sector_df['PEG Ratio'].median(),
        }
    
    # Calculate S&P 500 averages
    sp500_avg = {
        'PE Ratio': df['PE Ratio'].median(),
        'Price to Book': df['Price to Book'].median(),
        'Price to Sales': df['Price to Sales'].median(),
        'EV to EBITDA': df['EV to EBITDA'].median(),
        'PEG Ratio': df['PEG Ratio'].median(),
    }
    
    # Calculate valuation scores for each company
    valuation_scores = []
    valuation_details = []
    growth_scores = []
    
    for idx, row in df.iterrows():
        sector = row['Sector']
        sector_avg = sector_avgs.get(sector, {})
        
        score, details = calculate_valuation_score(row, sector_avg, sp500_avg)
        valuation_scores.append(score)
        valuation_details.append(details)
        
        growth_score = calculate_growth_score(row)
        growth_scores.append(growth_score)
    
    df['Valuation Score'] = valuation_scores
    df['Growth Score'] = growth_scores
    df['Valuation Details'] = valuation_details
    
    # Determine if undervalued or overvalued
    df['Valuation Status'] = df['Valuation Score'].apply(
        lambda x: 'Undervalued' if pd.notna(x) and x < -0.1 
        else 'Fairly Valued' if pd.notna(x) and -0.1 <= x <= 0.1 
        else 'Overvalued' if pd.notna(x) 
        else 'Unknown'
    )
    
    # Calculate composite investment score (weighted: 70% valuation, 30% growth)
    # Lower composite score = better investment opportunity
    df['Investment Score'] = df.apply(
        lambda row: (
            (row['Valuation Score'] * 0.7) - (row['Growth Score'] / 100 * 0.3)
            if pd.notna(row['Valuation Score']) and pd.notna(row['Growth Score'])
            else None
        ),
        axis=1
    )
    
    return df, sector_avgs, sp500_avg

def get_top_opportunities(df, n=3):
    """Get top N investment opportunities"""
    # Filter out companies with missing investment scores
    valid_df = df[df['Investment Score'].notna()].copy()
    
    if valid_df.empty:
        return pd.DataFrame()
    
    # Sort by investment score (lower is better)
    top_opportunities = valid_df.nsmallest(n, 'Investment Score')
    
    return top_opportunities

