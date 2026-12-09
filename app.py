
import streamlit as st
import pandas as pd
import json
import plotly.express as px

st.set_page_config(page_title="SA Labour Dashboard", layout="wide")

# Custom CSS for the dark theme cards
st.markdown("""
<style>
.kpi-container { display: flex; justify-content: space-between; gap: 15px; margin-bottom: 20px; }
.kpi-card { background-color: #1E1E2E; border: 1px solid #4C72B0; border-radius: 10px; padding: 20px; flex: 1; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
.kpi-title { color: #A0A0B0; font-size: 14px; font-weight: 600; text-transform: uppercase; margin-bottom: 5px; }
.kpi-value { color: #4C72B0; font-size: 32px; font-weight: bold; margin: 0; }
.kpi-subtitle { color: #FF6B6B; font-size: 14px; margin-top: 5px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    with open('dashboard_data.json', 'r') as f:
        return pd.DataFrame(json.load(f))

# Load the raw data
df_raw = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("🎛️ Dashboard Filters")
selected_province = st.sidebar.multiselect("Select Province(s)", df_raw['Province'].unique(), default=df_raw['Province'].unique())
selected_gender = st.sidebar.multiselect("Select Gender", df_raw['Gender'].unique(), default=df_raw['Gender'].unique())

# Filter the dataframe based on selections
df = df_raw[(df_raw['Province'].isin(selected_province)) & (df_raw['Gender'].isin(selected_gender))]

# If user deselects everything, show a warning
if df.empty:
    st.warning("Please select at least one Province and Gender from the sidebar.")
    st.stop()

# Helper function to calculate rate on the fly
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

# Calculate KPIs dynamically based on filters
overall_rate = get_rate(df)
age_groups = pd.cut(df['Age'], bins=[15, 24, 34, 44, 54, 64], labels=["15-24", "25-34", "35-44", "45-54", "55-64"])
youth_rate = get_rate(df[age_groups == "15-24"])

# Province with highest rate in current selection
prov_rates = df.groupby('Province').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False)
highest_prov = prov_rates.iloc[0] if not prov_rates.empty else {'Province': 'N/A', 'Rate': 0}

female_rate = get_rate(df[df['Gender'] == 'Female'])

# Render KPI Cards
html_content = f"""
<div class="kpi-container">
    <div class="kpi-card"><div class="kpi-title">Overall Unemployment</div><div class="kpi-value">{overall_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Youth (15-24)</div><div class="kpi-value">{youth_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Highest Province</div><div class="kpi-value">{highest_prov['Rate']:.1f}%</div><div class="kpi-subtitle">{highest_prov['Province']}</div></div>
    <div class="kpi-card"><div class="kpi-title">Female Unemployment</div><div class="kpi-value">{female_rate:.1f}%</div></div>
</div>
"""
st.markdown(html_content, unsafe_allow_html=True)
st.divider()

# --- CHARTS ---
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("📍 Unemployment by Province")
    fig_prov = px.bar(prov_rates.sort_values('Rate', ascending=True), 
                      x='Rate', y='Province', orientation='h', 
                      color='Rate', color_continuous_scale='Reds', text_auto='.1f', template='plotly_dark')
    fig_prov.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_prov, use_container_width=True)

with row1_col2:
    st.subheader("🎓 Education vs. Unemployment")
    edu_rates = df.groupby('Education').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=True)
    fig_edu = px.bar(edu_rates, x='Rate', y='Education', orientation='h', 
                     color='Rate', color_continuous_scale='Blues', text_auto='.1f', template='plotly_dark')
    fig_edu.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_edu, use_container_width=True)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("👶 Youth Unemployment Crisis")
    age_rates = df.groupby(age_groups, observed=False).apply(get_rate).reset_index(name='Rate')
    age_rates.columns = ['Age Group', 'Rate']
    fig_age = px.line(age_rates, x='Age Group', y='Rate', markers=True, template='plotly_dark')
    fig_age.update_layout(xaxis_title="Age Group", yaxis_title="Rate (%)")
    fig_age.update_traces(line_color='#d62728', line_width=3) 
    st.plotly_chart(fig_age, use_container_width=True)

with row2_col2:
    st.subheader("🚻 Unemployment by Gender")
    gender_rates = df.groupby('Gender').apply(get_rate).reset_index(name='Rate')
    fig_gen = px.pie(gender_rates, names='Gender', values='Rate', hole=0.5,
                     color_discrete_sequence=['#4C72B0', '#C44E52'], template='plotly_dark')
    st.plotly_chart(fig_gen, use_container_width=True)
