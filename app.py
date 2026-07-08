import streamlit as st
from src.data_pipeline import fetch_company_data, load_company_metrics, build_database
from src.dcf import run_dcf_analysis

st.set_page_config(page_title='ValuAI', page_icon='📈', layout='wide')
st.title('ValuAI Explainable DCF Engine')

st.sidebar.header('Company Selection')
ticker = st.sidebar.text_input('Ticker', 'AAPL').strip().upper()

if st.sidebar.button('Load Company Data'):
    with st.spinner('Fetching financial data...'):
        company = fetch_company_data(ticker)
        if company:
            build_database(company)
            metrics = load_company_metrics(ticker)
            st.session_state['company'] = company
            st.session_state['metrics'] = metrics
            st.success(f'Loaded {ticker}')
        else:
            st.error('Unable to fetch company data. Check the ticker and try again.')

if 'company' in st.session_state and 'metrics' in st.session_state:
    company = st.session_state['company']
    metrics = st.session_state['metrics']

    st.subheader(company.name)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Ticker', company.ticker)
    col2.metric('Industry', company.industry)
    col3.metric('Sector', company.sector)
    col4.metric('Market Price', f"${company.price:,.2f}")

    st.subheader('DCF Analysis')
    with st.expander('Assumptions', expanded=True):
        revenue_growth = st.slider('Revenue Growth (%)', 1.0, 20.0, 8.0, 0.5)
        wacc = st.slider('WACC (%)', 4.0, 20.0, 9.0, 0.25)
        terminal_growth = st.slider('Terminal Growth (%)', 1.0, 5.0, 2.5, 0.1)
        projection_years = st.slider('Projection Years', 5, 10, 5)

    if st.button('Run Valuation'):
        with st.spinner('Running DCF...'):
            result = run_dcf_analysis(metrics, revenue_growth, wacc, terminal_growth, projection_years)
            st.session_state['valuation'] = result

    if 'valuation' in st.session_state:
        result = st.session_state['valuation']
        st.metric('Intrinsic Value per Share', f"${result['intrinsic_value_per_share']:.2f}")
        st.metric('Upside / Downside', f"{result['upside_pct']:.2f}%")
        st.dataframe(result['forecast'])
else:
    st.info('Enter a ticker and load company data to begin.')
