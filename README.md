# South Africa Labour Market Dashboard

An interactive, full-stack data dashboard analyzing the **Quarterly Labour Force Survey (QLFS) 2025 Q3**, sourced from Statistics South Africa via DataFirst.

**🔗 [View the Live Dashboard Here](https://sa-data-dashboard-e4ziavtv3asg-mkq6h3hzw.streamlit.app/)**
### Dashboard Preview
![Overview](dashboard-preview.png)

### Machine Learning Forecast
![ML Forecast](dashboard-ml.png)

## Project Overview
This project processes raw, weighted microdata (over 30,000 rows) from Stats SA to visualize and forecast the unemployment crisis in South Africa. It features dynamic filtering, interactive charts, a downloadable data table, and a Machine Learning forecasting model.

### Key Features & Insights
*   **Interactive Filtering:** Users can filter by Province, Gender, and Population Group to see real-time updates across all charts.
*   **The Youth Crisis:** The dashboard reveals that youth (15-24) unemployment is consistently ~2x higher than adult unemployment.
*   **Predictive ML:** Integrates a Scikit-Learn Linear Regression model to forecast youth unemployment for the next 3 quarters.
*   **Data Export:** Users can download the aggregated, filtered data as a CSV.

## Tech Stack
*   **Data Processing:** Python (Pandas, NumPy)
*   **Machine Learning:** Scikit-Learn (Linear Regression)
*   **Frontend/Visualization:** Streamlit, Plotly Express
*   **Deployment:** Streamlit Community Cloud

## How to Run Locally
If you want to run this project on your own machine:
1. Clone the repository: `git clone https://github.com/ThabisileMoloi/sa-data-dashboard.git`
2. Install the requirements: `pip install -r requirements.txt`
3. Run the app: `streamlit run app.py`

## Author
**Thabisile Moloi**
*   [LinkedIn](https://www.linkedin.com/in/your-linkedin-url/)
*   [GitHub](https://github.com/ThabisileMoloi)
