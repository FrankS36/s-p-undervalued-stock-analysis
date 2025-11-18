"""
Streamlit app for S&P 500 valuation analysis and investment opportunities
"""
import streamlit as st
import pandas as pd
import time
from data_fetcher import fetch_all_companies_data, get_sp500_tickers
from valuation_analyzer import analyze_valuations, get_top_opportunities

st.set_page_config(
    page_title="S&P 500 Valuation Analyzer",
    page_icon="📈",
    layout="wide"
)

st.title("📈 S&P 500 Valuation Analyzer")
st.markdown("Analyze S&P 500 companies to find undervalued investment opportunities")

# Sidebar for controls
st.sidebar.header("Controls")

# Option to limit companies for faster testing
limit_companies = st.sidebar.number_input(
    "Limit number of companies (0 for all)",
    min_value=0,
    max_value=500,
    value=0,
    help="Use a smaller number for faster testing (e.g., 50)"
)

if limit_companies == 0:
    limit_companies = None

# Fetch data button
if st.sidebar.button("🔄 Fetch & Analyze Data", type="primary"):
    with st.spinner("Fetching S&P 500 data... This may take a few minutes."):
        df = fetch_all_companies_data(limit=limit_companies)
        
        if not df.empty:
            st.session_state['company_data'] = df
            st.session_state['data_loaded'] = True
            st.success(f"Successfully loaded data for {len(df)} companies!")
        else:
            st.error("Failed to fetch data. Please try again.")

# Check if data is already loaded
if 'data_loaded' not in st.session_state:
    st.info("👈 Click 'Fetch & Analyze Data' in the sidebar to get started")
    st.stop()

df = st.session_state['company_data']

# Analyze valuations
with st.spinner("Analyzing valuations..."):
    df_analyzed, sector_avgs, sp500_avg = analyze_valuations(df.copy())
    top_opportunities = get_top_opportunities(df_analyzed, n=3)

# Main content
tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Top Opportunities", "📊 All Companies", "📈 Valuation Metrics", "❓ FAQ: Understanding Ratios", "ℹ️ About"])

with tab1:
    st.header("Top 3 Investment Opportunities")
    st.markdown("Companies ranked by undervaluation and growth potential")
    
    if top_opportunities.empty:
        st.warning("No investment opportunities found. Try fetching more data.")
    else:
        for idx, (_, company) in enumerate(top_opportunities.iterrows(), 1):
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.subheader(f"#{idx}: {company['Company Name']} ({company['Ticker']})")
                    st.write(f"**Sector:** {company['Sector']}")
                    st.write(f"**Industry:** {company['Industry']}")
                
                with col2:
                    st.metric("Valuation Status", company['Valuation Status'])
                    st.metric("Investment Score", f"{company['Investment Score']:.3f}")
                
                with col3:
                    st.metric("Current Price", f"${company['Current Price']:.2f}" if pd.notna(company['Current Price']) else "N/A")
                    st.metric("Market Cap", f"${company['Market Cap']/1e9:.2f}B" if pd.notna(company['Market Cap']) else "N/A")
                
                # Key metrics
                metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)
                
                with metrics_col1:
                    st.metric("P/E Ratio", f"{company['PE Ratio']:.2f}" if pd.notna(company['PE Ratio']) else "N/A")
                    st.metric("P/B Ratio", f"{company['Price to Book']:.2f}" if pd.notna(company['Price to Book']) else "N/A")
                
                with metrics_col2:
                    st.metric("P/S Ratio", f"{company['Price to Sales']:.2f}" if pd.notna(company['Price to Sales']) else "N/A")
                    st.metric("EV/EBITDA", f"{company['EV to EBITDA']:.2f}" if pd.notna(company['EV to EBITDA']) else "N/A")
                
                with metrics_col3:
                    st.metric("PEG Ratio", f"{company['PEG Ratio']:.2f}" if pd.notna(company['PEG Ratio']) else "N/A")
                    st.metric("Revenue Growth", f"{company['Revenue Growth']*100:.2f}%" if pd.notna(company['Revenue Growth']) else "N/A")
                
                with metrics_col4:
                    st.metric("DCF Upside", f"{company['DCF Upside']:.2f}%" if pd.notna(company['DCF Upside']) else "N/A")
                    st.metric("ROE", f"{company['ROE']*100:.2f}%" if pd.notna(company['ROE']) else "N/A")
                
                st.divider()

with tab2:
    st.header("All Companies Analysis")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        valuation_filter = st.selectbox(
            "Filter by Valuation Status",
            ["All", "Undervalued", "Fairly Valued", "Overvalued", "Unknown"]
        )
    
    with col2:
        sector_filter = st.selectbox(
            "Filter by Sector",
            ["All"] + sorted(df_analyzed['Sector'].unique().tolist())
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            ["Investment Score", "Valuation Score", "Growth Score", "Market Cap", "PE Ratio"]
        )
    
    # Apply filters
    filtered_df = df_analyzed.copy()
    
    if valuation_filter != "All":
        filtered_df = filtered_df[filtered_df['Valuation Status'] == valuation_filter]
    
    if sector_filter != "All":
        filtered_df = filtered_df[filtered_df['Sector'] == sector_filter]
    
    # Sort
    if sort_by in filtered_df.columns:
        ascending = sort_by in ["Investment Score", "Valuation Score"]
        filtered_df = filtered_df.sort_values(by=sort_by, ascending=ascending, na_position='last')
    
    # Display table
    display_columns = [
        'Ticker', 'Company Name', 'Sector', 'Current Price', 'Market Cap',
        'PE Ratio', 'Price to Book', 'Price to Sales', 'PEG Ratio', 'EV to EBITDA',
        'Revenue Growth', 'Valuation Status', 'Investment Score'
    ]
    
    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )
    
    st.download_button(
        "Download CSV",
        filtered_df[display_columns].to_csv(index=False),
        "sp500_valuation_analysis.csv",
        "text/csv"
    )

with tab3:
    st.header("Valuation Metrics Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("S&P 500 Averages")
        st.metric("P/E Ratio", f"{sp500_avg['PE Ratio']:.2f}" if pd.notna(sp500_avg['PE Ratio']) else "N/A")
        st.metric("P/B Ratio", f"{sp500_avg['Price to Book']:.2f}" if pd.notna(sp500_avg['Price to Book']) else "N/A")
        st.metric("P/S Ratio", f"{sp500_avg['Price to Sales']:.2f}" if pd.notna(sp500_avg['Price to Sales']) else "N/A")
        st.metric("EV/EBITDA", f"{sp500_avg['EV to EBITDA']:.2f}" if pd.notna(sp500_avg['EV to EBITDA']) else "N/A")
        st.metric("PEG Ratio", f"{sp500_avg['PEG Ratio']:.2f}" if pd.notna(sp500_avg['PEG Ratio']) else "N/A")
    
    with col2:
        st.subheader("Valuation Distribution")
        valuation_counts = df_analyzed['Valuation Status'].value_counts()
        st.bar_chart(valuation_counts)
    
    st.subheader("Sector Averages")
    sector_df = pd.DataFrame(sector_avgs).T
    sector_df.index.name = 'Sector'
    st.dataframe(sector_df, use_container_width=True)

with tab4:
    st.header("❓ FAQ: Understanding Financial Ratios")
    st.markdown("""
    ### Don't know what these ratios mean? You're in the right place!
    
    This guide explains each financial ratio in simple terms and why it matters for investment decisions.
    """)
    
    st.divider()
    
    # P/E Ratio
    with st.expander("📊 P/E Ratio (Price-to-Earnings Ratio)", expanded=True):
        st.markdown("""
        **What it is:** The P/E ratio tells you how much investors are willing to pay for each dollar of a company's earnings.
        
        **How to calculate it:** Stock Price ÷ Earnings Per Share
        
        **What it means:**
        - **Lower P/E (e.g., 10-15):** The stock might be undervalued or the company is less popular. You're paying less for each dollar of earnings.
        - **Higher P/E (e.g., 30+):** The stock might be overvalued, OR investors expect strong future growth. You're paying more for each dollar of earnings.
        - **Average P/E:** For the S&P 500, it's typically around 15-25.
        
        **Why it matters:** It helps you compare if a stock is expensive or cheap relative to how much money the company makes. A company with a P/E of 10 means you're paying $10 for every $1 of earnings, while a P/E of 30 means you're paying $30 for every $1.
        
        **Example:** If Company A has a P/E of 12 and Company B has a P/E of 35, Company A is generally considered cheaper (assuming similar growth prospects).
        
        **⚠️ Watch out:** P/E ratios can be misleading for companies that are losing money (negative earnings) or have very volatile earnings.
        """)
    
    # P/B Ratio
    with st.expander("📚 P/B Ratio (Price-to-Book Ratio)"):
        st.markdown("""
        **What it is:** The P/B ratio compares a company's stock price to its "book value" (the value of all its assets minus its debts).
        
        **How to calculate it:** Stock Price ÷ Book Value Per Share
        
        **What it means:**
        - **P/B < 1:** The stock is trading for less than the company's book value. This could mean it's undervalued, OR the company has serious problems.
        - **P/B = 1-3:** Generally considered reasonable for most companies.
        - **P/B > 3:** The stock is trading at a premium to book value. This is common for companies with valuable intangible assets (like brand names, patents, or technology).
        
        **Why it matters:** It tells you if you're paying more or less than what the company is "worth" on paper. It's especially useful for companies with lots of physical assets (like banks or manufacturing companies).
        
        **Example:** If a company's book value is $50 per share but the stock trades at $30, the P/B is 0.6, suggesting it might be undervalued.
        
        **⚠️ Watch out:** Book value doesn't include intangible assets like brand value or intellectual property, so tech companies often have high P/B ratios.
        """)
    
    # P/S Ratio
    with st.expander("💰 P/S Ratio (Price-to-Sales Ratio)"):
        st.markdown("""
        **What it is:** The P/S ratio compares a company's stock price to its revenue (sales).
        
        **How to calculate it:** Market Cap ÷ Total Revenue (or Stock Price ÷ Revenue Per Share)
        
        **What it means:**
        - **Lower P/S (e.g., 0.5-2):** The stock might be undervalued relative to sales. You're paying less for each dollar of revenue.
        - **Higher P/S (e.g., 5+):** The stock might be overvalued, OR investors expect rapid sales growth. You're paying more for each dollar of revenue.
        - **Average P/S:** Varies by industry, but typically 1-3 for mature companies.
        
        **Why it matters:** Unlike P/E, P/S works even when a company isn't profitable yet. It's useful for comparing companies in the same industry and for evaluating startups or companies that are reinvesting heavily (and thus have low or no earnings).
        
        **Example:** A company with $1 billion in sales and a $2 billion market cap has a P/S of 2, meaning investors are paying $2 for every $1 of sales.
        
        **⚠️ Watch out:** A low P/S doesn't mean a good investment if the company has no path to profitability.
        """)
    
    # PEG Ratio
    with st.expander("🚀 PEG Ratio (Price/Earnings to Growth Ratio)"):
        st.markdown("""
        **What it is:** The PEG ratio adjusts the P/E ratio for a company's expected earnings growth rate. It's like asking: "Is this P/E ratio justified by the company's growth?"
        
        **How to calculate it:** P/E Ratio ÷ Earnings Growth Rate (as a percentage)
        
        **What it means:**
        - **PEG < 1:** Generally considered undervalued. The stock price is low relative to its growth rate.
        - **PEG = 1:** The stock is fairly valued. Growth matches the P/E ratio.
        - **PEG > 1:** The stock might be overvalued. You're paying a premium that may not be justified by growth.
        
        **Why it matters:** A company with a high P/E ratio might still be a good buy if it's growing fast enough. PEG helps you see if growth justifies the price. It's one of the most useful ratios for growth investors.
        
        **Example:** 
        - Company A: P/E of 30, growing at 30% per year → PEG = 1.0 (fairly valued)
        - Company B: P/E of 30, growing at 15% per year → PEG = 2.0 (might be overvalued)
        - Company C: P/E of 15, growing at 20% per year → PEG = 0.75 (potentially undervalued)
        
        **⚠️ Watch out:** Growth rates are estimates and can be unreliable. Also, PEG works best for companies with consistent, predictable growth.
        """)
    
    # EV/EBITDA
    with st.expander("🏢 EV/EBITDA (Enterprise Value to EBITDA)"):
        st.markdown("""
        **What it is:** EV/EBITDA compares a company's total value (including debt) to its operating profitability (before interest, taxes, and accounting adjustments).
        
        **How to calculate it:** Enterprise Value ÷ EBITDA
        - **Enterprise Value** = Market Cap + Debt - Cash
        - **EBITDA** = Earnings Before Interest, Taxes, Depreciation, and Amortization
        
        **What it means:**
        - **Lower EV/EBITDA (e.g., 5-10):** The company might be undervalued relative to its operating cash flow.
        - **Higher EV/EBITDA (e.g., 15+):** The company might be overvalued, OR it's a high-growth company with strong future prospects.
        - **Average EV/EBITDA:** Varies by industry, typically 8-12 for mature companies.
        
        **Why it matters:** 
        - It's useful for comparing companies with different debt levels and tax situations.
        - It focuses on operating performance, ignoring financing and accounting decisions.
        - It's popular for valuing companies in mergers and acquisitions.
        
        **Example:** A company with an Enterprise Value of $10 billion and EBITDA of $1 billion has an EV/EBITDA of 10, meaning investors are paying 10 times the company's operating profit.
        
        **⚠️ Watch out:** EBITDA ignores the cost of debt and capital expenditures, which are real expenses. Companies with lots of debt might look better on this metric than they actually are.
        """)
    
    # DCF Upside
    with st.expander("💎 DCF Upside (Discounted Cash Flow Analysis)"):
        st.markdown("""
        **What it is:** DCF is a method to estimate a company's "true" value by predicting its future cash flows and discounting them back to today's dollars. "Upside" means how much higher the estimated value is compared to the current stock price.
        
        **How it works:** Analysts predict future cash flows, apply a discount rate (to account for risk and time), and calculate what the company is "really worth."
        
        **What it means:**
        - **Positive DCF Upside (e.g., +20%):** Analysts think the stock is worth more than its current price. The stock might be undervalued.
        - **Negative DCF Upside (e.g., -15%):** Analysts think the stock is worth less than its current price. The stock might be overvalued.
        - **Near Zero:** The stock is trading close to its estimated fair value.
        
        **Why it matters:** DCF is considered one of the most thorough valuation methods because it looks at the company's ability to generate cash (which is what ultimately matters). It's forward-looking and considers the time value of money.
        
        **Example:** If a stock trades at $100 but DCF analysis suggests it's worth $120, the DCF upside is +20%, suggesting potential for price appreciation.
        
        **⚠️ Watch out:** 
        - DCF relies heavily on assumptions about future growth, discount rates, and cash flows. Small changes in assumptions can lead to very different results.
        - In this app, we use analyst target prices as a proxy for DCF estimates, which may not be perfect.
        - DCF works better for stable, predictable companies than for volatile or early-stage companies.
        """)
    
    # Additional helpful metrics
    st.divider()
    st.subheader("📈 Other Important Metrics You'll See")
    
    with st.expander("📊 Revenue Growth"):
        st.markdown("""
        **What it is:** The percentage increase in a company's sales/revenue over a period (usually year-over-year).
        
        **Why it matters:** Growing revenue is a sign of a healthy, expanding business. Consistent revenue growth often leads to higher stock prices over time.
        
        **What to look for:** Positive growth is good, but compare it to competitors and the overall economy. 10-20% growth is strong for mature companies, while startups might grow 50%+.
        """)
    
    with st.expander("💵 ROE (Return on Equity)"):
        st.markdown("""
        **What it is:** How efficiently a company uses shareholders' money to generate profits.
        
        **How to calculate it:** Net Income ÷ Shareholders' Equity
        
        **Why it matters:** A higher ROE means the company is better at turning your investment into profits. It's a measure of management effectiveness.
        
        **What to look for:** 
        - ROE > 15% is generally considered good
        - Compare ROE to competitors in the same industry
        - Consistent ROE over time is better than volatile ROE
        """)
    
    with st.expander("💡 How to Use These Ratios Together"):
        st.markdown("""
        **Don't rely on just one ratio!** Here's how to think about them:
        
        1. **Start with P/E and PEG:** These give you a quick sense of whether a stock is cheap or expensive relative to earnings and growth.
        
        2. **Check P/B for asset-heavy companies:** If a company has lots of physical assets (banks, real estate, manufacturing), P/B is especially useful.
        
        3. **Use P/S for unprofitable companies:** If a company isn't making money yet, P/S can still tell you if it's reasonably priced.
        
        4. **EV/EBITDA for comparisons:** When comparing companies in the same industry, EV/EBITDA helps normalize for different debt levels.
        
        5. **DCF for the big picture:** DCF gives you an analyst's estimate of fair value, but remember it's based on assumptions.
        
        6. **Compare to sector averages:** A P/E of 20 might be high for a utility company but low for a tech company. Always compare to similar companies!
        
        7. **Look for consistency:** A company that looks good on multiple ratios is generally more attractive than one that only looks good on one.
        
        **Remember:** These ratios are tools, not answers. Always do your own research and consider the company's business model, competitive position, and future prospects.
        """)
    
    st.divider()
    st.info("💡 **Tip:** Bookmark this page and refer back to it as you explore different companies. Understanding these ratios will help you make more informed investment decisions!")

with tab5:
    st.header("About This App")
    st.markdown("""
    ### S&P 500 Valuation Analyzer
    
    This application analyzes S&P 500 companies to identify undervalued investment opportunities.
    
    **Valuation Metrics Used:**
    - **P/E Ratio** (Price-to-Earnings): Lower is better
    - **P/B Ratio** (Price-to-Book): Lower is better
    - **P/S Ratio** (Price-to-Sales): Lower is better
    - **PEG Ratio** (Price/Earnings to Growth): Lower is better
    - **EV/EBITDA** (Enterprise Value to EBITDA): Lower is better
    - **DCF Upside** (Discounted Cash Flow): Higher is better
    
    **Investment Scoring:**
    - Companies are compared against their sector averages
    - Investment score combines valuation (70% weight) and growth potential (30% weight)
    - Lower investment score = better opportunity
    
    **Data Source:**
    - Financial data from Yahoo Finance via yfinance
    - S&P 500 company list from Wikipedia
    
    **Note:** This is an MVP tool for educational purposes. Always conduct thorough research before making investment decisions.
    """)

