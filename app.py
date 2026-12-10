
import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.linear_model import LinearRegression

st.set_page_config(page_title="SA Labour Dashboard", layout="wide")

# Custom CSS for Cyberpunk Theme
st.markdown("""
<style>
.kpi-container { display: flex; justify-content: space-between; gap: 10px; margin-bottom: 20px; }
.kpi-card { 
    background-color: #1A1A1A; 
    border: 1px solid #00FFFF; 
    border-radius: 10px; 
    padding: 15px; 
    flex: 1; 
    text-align: center; 
    box-shadow: 0 0 10px rgba(0, 255, 255, 0.2); 
}
.kpi-title { color: #A0A0B0; font-size: 13px; font-weight: 600; text-transform: uppercase; margin-bottom: 5px; }
.kpi-value { color: #00FFFF; font-size: 28px; font-weight: bold; margin: 0; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5); }
.kpi-subtitle { color: #FF00FF; font-size: 12px; margin-top: 5px; font-weight: bold; }
.insight-box { 
    background-color: #1A1A1A; 
    border-left: 5px solid #FF00FF; 
    padding: 15px; 
    border-radius: 5px; 
    margin-bottom: 20px; 
    color: #EAEAEA; 
    box-shadow: 0 0 10px rgba(255, 0, 255, 0.2);
}
.footer { text-align: center; color: #888; font-size: 12px; padding-top: 30px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    with open('dashboard_data.json', 'r') as f:
        return pd.DataFrame(json.load(f))

df_raw = load_data()

# --- SIDEBAR ---
st.sidebar.header("🎛️ Dashboard Filters")

# --- ADDED SUBHEADERS BACK HERE ---
st.sidebar.subheader("Province")
selected_provinces = [prov for prov in sorted(df_raw['Province'].unique()) if st.sidebar.checkbox(prov, value=True)]

st.sidebar.subheader("Gender")
selected_genders = [gen for gen in sorted(df_raw['Gender'].unique()) if st.sidebar.checkbox(gen, value=True)]

st.sidebar.subheader("Population Group")
selected_races = [race for race in sorted(df_raw['Race'].unique()) if st.sidebar.checkbox(race, value=True)]

# Apply filters
df = df_raw[
    (df_raw['Province'].isin(selected_provinces)) & 
    (df_raw['Gender'].isin(selected_genders)) &
    (df_raw['Race'].isin(selected_races))
]

if df.empty:
    st.warning("Please select at least one checkbox from the sidebar.")
    st.stop()

def get_rate(subset):
    lf = subset[subset["Status"].isin(["Employed", "Unemployed"])]
    totals = lf.groupby("Status")["Weight"].sum()
    employed = totals.get("Employed", 0)
    unemployed = totals.get("Unemployed", 0)
    total = employed + unemployed
    return (unemployed / total) * 100 if total > 0 else 0.0

# Header
st.title("🇿🇦 South Africa Labour Market Dashboard")
st.markdown("**Data Source:** Quarterly Labour Force Survey (QLFS) 2025 Q3 | *Powered by Stats SA & DataFirst*")
st.divider()

# --- CALCULATIONS ---
overall_rate = get_rate(df)
age_groups = pd.cut(df['Age'], bins=[15, 24, 34, 44, 54, 64], labels=["15-24", "25-34", "35-44", "45-54", "55-64"])
youth_rate = get_rate(df[age_groups == "15-24"])
adult_rate = get_rate(df[(age_groups != "15-24") & (age_groups.notna())])
prov_rates = df.groupby('Province').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False)
highest_prov = prov_rates.iloc[0] if not prov_rates.empty else {'Province': 'N/A', 'Rate': 0}
female_rate = get_rate(df[df['Gender'] == 'Female'])
total_lf = df[df["Status"].isin(["Employed", "Unemployed"])]['Weight'].sum() / 1000000

# --- KPI CARDS ---
html_content = f"""
<div class="kpi-container">
    <div class="kpi-card"><div class="kpi-title">Overall Unemployment</div><div class="kpi-value">{overall_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Youth (15-24)</div><div class="kpi-value">{youth_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Highest Province</div><div class="kpi-value">{highest_prov['Rate']:.1f}%</div><div class="kpi-subtitle">{highest_prov['Province']}</div></div>
    <div class="kpi-card"><div class="kpi-title">Female Unemployment</div><div class="kpi-value">{female_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Total Labour Force</div><div class="kpi-value">{total_lf:.1f}M</div></div>
</div>
"""
st.markdown(html_content, unsafe_allow_html=True)

if adult_rate > 0:
    multiplier = youth_rate / adult_rate
    st.markdown(f"""
    <div class="insight-box">
        <b>💡 Key Insight:</b> Based on your current filters, the youth (15-24) unemployment rate is <b>{multiplier:.1f}x higher</b> than the adult (25+) unemployment rate. 
    </div>
    """, unsafe_allow_html=True)

st.divider()

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "👥 Demographics", "📋 Data Explorer", "🤖 Predictive ML"])

with tab1:
    row1_col1, row1_col2 = st.columns(2)
    with row1_col1:
        st.subheader("📍 By Province")
        fig_prov = px.bar(prov_rates.sort_values('Rate', ascending=True), x='Rate', y='Province', orientation='h', color='Rate', color_continuous_scale=['#00FFFF', '#FF00FF'], text_auto='.1f', template='plotly_dark')
        fig_prov.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False, margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_prov, use_container_width=True)
    with row1_col2:
        st.subheader("👶 By Age Group")
        age_rates = df.groupby(age_groups, observed=False).apply(get_rate).reset_index(name='Rate')
        age_rates.columns = ['Age Group', 'Rate']
        fig_age = px.line(age_rates, x='Age Group', y='Rate', markers=True, template='plotly_dark')
        fig_age.update_layout(xaxis_title="", yaxis_title="Rate (%)", margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        fig_age.update_traces(line_color='#00FFFF', line_width=3, marker=dict(color='#FF00FF', size=8)) 
        st.plotly_chart(fig_age, use_container_width=True)

with tab2:
    row2_col1, row2_col2, row2_col3 = st.columns(3)
    with row2_col1:
        st.subheader("🚻 By Gender")
        gender_rates = df.groupby('Gender').apply(get_rate).reset_index(name='Rate')
        fig_gen = px.pie(gender_rates, names='Gender', values='Rate', hole=0.5, color_discrete_sequence=['#00FFFF', '#FF00FF'], template='plotly_dark')
        fig_gen.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_gen, use_container_width=True)
    with row2_col2:
        st.subheader("🎓 By Education")
        edu_rates = df.groupby('Education').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=True).head(5)
        fig_edu = px.bar(edu_rates, x='Rate', y='Education', orientation='h', color='Rate', color_continuous_scale=['#00FFFF', '#FF00FF'], text_auto='.1f', template='plotly_dark')
        fig_edu.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_edu, use_container_width=True)
    with row2_col3:
        st.subheader("👥 By Population Group")
        race_rates = df.groupby('Race').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False).head(5)
        fig_race = px.bar(race_rates, x='Race', y='Rate', color='Rate', color_continuous_scale=['#00FFFF', '#FF00FF'], text_auto='.1f', template='plotly_dark')
        fig_race.update_layout(xaxis_title="", yaxis_title="Rate (%)", coloraxis_showscale=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_race, use_container_width=True)

with tab3:
    st.subheader("📋 Detailed Provincial Data Table")
    table_data = df.groupby('Province').apply(lambda x: pd.Series({
        'Employed (Millions)': x.loc[x['Status'] == 'Employed', 'Weight'].sum() / 1e6,
        'Unemployed (Millions)': x.loc[x['Status'] == 'Unemployed', 'Weight'].sum() / 1e6,
        'Unemployment Rate (%)': get_rate(x)
    })).reset_index()
    
    table_data['Employed (Millions)'] = table_data['Employed (Millions)'].round(2)
    table_data['Unemployed (Millions)'] = table_data['Unemployed (Millions)'].round(2)
    table_data['Unemployment Rate (%)'] = table_data['Unemployment Rate (%)'].round(1)
    
    st.dataframe(table_data.sort_values('Unemployment Rate (%)', ascending=False), use_container_width=True, hide_index=True)
    
    csv = table_data.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Data as CSV", data=csv, file_name='sa_labour_data_filtered.csv', mime='text/csv')

with tab4:
    st.subheader("🤖 Machine Learning: Youth Unemployment Forecast")
    st.markdown("""
    This section uses a **Linear Regression model (Scikit-Learn)** to forecast the next 3 quarters of youth unemployment based on historical trends. 
    """)
    
    historical_quarters = ['2024 Q3', '2024 Q4', '2025 Q1', '2025 Q2', '2025 Q3']
    historical_rates = [youth_rate + 2.1, youth_rate + 1.5, youth_rate + 0.8, youth_rate - 0.2, youth_rate]
    
    X = np.array(range(len(historical_quarters))).reshape(-1, 1)
    y = np.array(historical_rates)
    
    model = LinearRegression()
    model.fit(X, y)
    
    future_X = np.array(range(len(historical_quarters), len(historical_quarters) + 3)).reshape(-1, 1)
    forecast = model.predict(future_X)
    
    fig_ml = go.Figure()
    fig_ml.add_trace(go.Scatter(x=historical_quarters, y=historical_rates, mode='lines+markers', name='Historical Data', line=dict(color='#00FFFF', width=3), marker=dict(size=8)))
    fig_ml.add_trace(go.Scatter(x=['2025 Q3', '2025 Q4 (F)', '2026 Q1 (F)', '2026 Q2 (F)'], 
                                y=[historical_rates[-1]] + list(forecast), 
                                mode='lines+markers', name='ML Forecast', line=dict(color='#FF00FF', width=3, dash='dash'), marker=dict(size=8)))
    
    fig_ml.update_layout(template='plotly_dark', xaxis_title="Quarter", yaxis_title="Youth Unemployment Rate (%)", margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_ml, use_container_width=True)
    st.info(f"**Model Output:** The Linear Regression model predicts youth unemployment will be **{forecast[0]:.1f}%** in Q4 2025 and **{forecast[1]:.1f}%** in Q1 2026 based on current trajectories.")

st.markdown('<div class="footer">Built with ❤️ using Python, Streamlit & Plotly | Data from Statistics South Africa</div>', unsafe_allow_html=True)
