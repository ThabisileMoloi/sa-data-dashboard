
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
        return json.load(f)

data = load_data()

st.title("🇿🇦 South Africa Labour Market Dashboard")
st.markdown("**Data Source:** Quarterly Labour Force Survey (QLFS) 2025 Q3 | *Powered by Stats SA & DataFirst*")
st.divider()

# KPI Cards
youth_rate = next(item['Unemployment_Rate'] for item in data['age_groups'] if item['Age_Group'] == '15-24')
highest_prov = data['provinces'][0]
female_rate = next(item['Unemployment_Rate'] for item in data['gender'] if item['Gender'] == 'Female')

html_content = f"""
<div class="kpi-container">
    <div class="kpi-card"><div class="kpi-title">Overall Unemployment</div><div class="kpi-value">{data['overall_rate']}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Youth (15-24)</div><div class="kpi-value">{youth_rate:.1f}%</div></div>
    <div class="kpi-card"><div class="kpi-title">Highest Province</div><div class="kpi-value">{highest_prov['Unemployment_Rate']:.1f}%</div><div class="kpi-subtitle">{highest_prov['Province']}</div></div>
    <div class="kpi-card"><div class="kpi-title">Female Unemployment</div><div class="kpi-value">{female_rate:.1f}%</div></div>
</div>
"""
st.markdown(html_content, unsafe_allow_html=True)
st.divider()

# Row 1: Map and Province Bar Chart
row1_col1, row1_col2 = st.columns([1.2, 1])

with row1_col1:
    st.subheader("🗺️ Provincial Unemployment Heatmap")
    df_map = pd.DataFrame(data['provinces'])
    # Bubble map sizing based on unemployment rate
    fig_map = px.scatter_geo(df_map, lat='lat', lon='lon', color='Unemployment_Rate',
                             size='Unemployment_Rate', hover_name='Province',
                             color_continuous_scale='Reds', template='plotly_dark',
                             projection='mercator', scope='africa')
    fig_map.update_geos(center=dict(lat=-29, lon=24), projection_scale=4, showcountries=True, countrycolor="Gray")
    fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0}, coloraxis_showscale=False)
    st.plotly_chart(fig_map, use_container_width=True)

with row1_col2:
    st.subheader("📍 Unemployment by Province")
    fig_prov = px.bar(df_map.sort_values('Unemployment_Rate', ascending=True), 
                      x='Unemployment_Rate', y='Province', orientation='h', 
                      color='Unemployment_Rate', color_continuous_scale='Reds', text_auto='.1f', template='plotly_dark')
    fig_prov.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_prov, use_container_width=True)

# Row 2: Age and Education
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("👶 Youth Unemployment Crisis")
    df_age = pd.DataFrame(data['age_groups'])
    fig_age = px.line(df_age, x='Age_Group', y='Unemployment_Rate', markers=True, template='plotly_dark')
    fig_age.update_layout(xaxis_title="Age Group", yaxis_title="Rate (%)")
    fig_age.update_traces(line_color='#d62728', line_width=3) 
    st.plotly_chart(fig_age, use_container_width=True)

with row2_col2:
    st.subheader("🎓 Education vs. Unemployment")
    df_edu = pd.DataFrame(data['education']).sort_values('Unemployment_Rate', ascending=True)
    fig_edu = px.bar(df_edu, x='Unemployment_Rate', y='Education', orientation='h', 
                     color='Unemployment_Rate', color_continuous_scale='Blues', text_auto='.1f', template='plotly_dark')
    fig_edu.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_edu, use_container_width=True)

st.divider()

# Row 3: Gender and Raw Data Table
row3_col1, row3_col2 = st.columns([1, 2])

with row3_col1:
    st.subheader("🚻 By Gender")
    df_gen = pd.DataFrame(data['gender'])
    fig_gen = px.pie(df_gen, names='Gender', values='Unemployment_Rate', hole=0.5,
                     color_discrete_sequence=['#4C72B0', '#C44E52'], template='plotly_dark')
    st.plotly_chart(fig_gen, use_container_width=True)

with row3_col2:
    st.subheader("📊 Provincial Data Table")
    st.dataframe(df_map[['Province', 'Unemployment_Rate']].sort_values('Unemployment_Rate', ascending=False), 
                 use_container_width=True, hide_index=True)
