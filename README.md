# Superstore Executive BI Dashboard

An interactive business intelligence dashboard built with **Streamlit** and **Plotly** to analyze sales and profit performance of a retail superstore (2014-2017).

## Live Demo
**https://superstore-bi-dashboard-mhemkr9dkidjutv9obxjcn.streamlit.app/**

## Screenshots
![Overview](screenshots/dashboard-overview.png)
![Charts](screenshots/dashboard-charts.png)
![Filtered view](screenshots/dashboard-filtered.png)

## Features
- 3 sidebar filters (Region, Category, Segment) with empty-state handling
- 4 KPI cards with year-over-year deltas (Sales, Profit, Profit Margin, Orders)
- 3 interactive Plotly charts: monthly trend, profit by sub-category, discount vs profit
- Automated insight callout that updates with the filters
- Download of the filtered data as CSV

## Dataset
Sample Superstore dataset (9,994 orders), stored in `data/superstore.csv` and loaded with a relative path and `@st.cache_data`.

## Run Locally
1. Clone the repository
2. Create and activate a virtual environment: `python -m venv .venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Launch the app: `streamlit run app.py`

## Business Recommendations
1. **Cap discounts at 20%.** Orders with discounts above 30% lost about $125K in total, while orders with no discount earned about $321K. Introduce an approval step for deeper discounts.
2. **Fix or reprice unprofitable sub-categories.** Tables (-$17.7K), Bookcases (-$3.5K) and Supplies (-$1.2K) lose money. Review supplier costs and prices, or reduce promotions on them.
3. **Grow Technology and improve Furniture margins.** Technology earns the highest profit ($145K, about 17% margin) while Furniture earns only about 2.5% margin on $742K of sales. Shift marketing toward Technology (Copiers and Phones) and rework Furniture pricing.

## Tech Stack
Python, Streamlit, Plotly, Pandas, NumPy, statsmodels