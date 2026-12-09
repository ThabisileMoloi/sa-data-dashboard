
import streamlit as st
import pandas as pd
import json
import plotly.express as px

st.set_page_config(page_title="SA Labour Dashboard", layout="wide")

@st.cache_data
def load_data():
    with open('dashboard_data.json', 'r') as f:
        return json.load(f)

data = load_data()

st.title("🇿🇦 South Africa Labour Market Dashboard")
st.markdown("**Data Source:** Quarterly Labour Force Survey (QLFS) 2025 Q3 | *Powered by Stats SA & DataFirst*")
st.divider()

# Extract metrics
youth_rate = next(item['Unemployment_Rate'] for item in data['age_groups'] if item['Age_Group'] == '15-24')
highest_prov = data['provinces'][0]
female_rate = next(item['Unemployment_Rate'] for item in data['gender'] if item['Gender'] == 'Female')

# Top KPI Section (Using native Streamlit so it doesn't break)
col1, col2, col3, col4 = st.columns(4)
col1.info(f"**Overall Unemployment**\n\n# {data['overall_rate']}%")
col2.info(f"**Youth (15-24) Unemployment**\n\n# {youth_rate:.1f}%")
col3.info(f"**Highest Province**\n\n# {highest_prov['Unemployment_Rate']:.1f}%\n{highest_prov['Province']}")
col4.info(f"**Female Unemployment**\n\n# {female_rate:.1f}%")

st.divider()

# Charts
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("📍 Unemployment by Province")
    df_prov = pd.DataFrame(data['provinces']).sort_values('Unemployment_Rate', ascending=True)
    fig_prov = px.bar(df_prov, x='Unemployment_Rate', y='Province', orientation='h', color='Unemployment_Rate', color_continuous_scale='Reds', text_auto='.1f', template='plotly_dark')
    fig_prov.update_layout(yaxis_title="", xaxis_title="Unemployment Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_prov, use_container_width=True)

with row1_col2:
    st.subheader("🎓 Education vs. Unemployment")
    df_edu = pd.DataFrame(data['education']).sort_values('Unemployment_Rate', ascending=True)
    fig_edu = px.bar(df_edu, x='Unemployment_Rate', y='Education', orientation='h', color='Unemployment_Rate', color_continuous_scale='Blues', text_auto='.1f', template='plotly_dark')
    fig_edu.update_layout(yaxis_title="", xaxis_title="Unemployment Rate (%)", coloraxis_showscale=False)
    st.plotly_chart(fig_edu, use_container_width=True)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("👶 Youth Unemployment Crisis")
    df_age = pd.DataFrame(data['age_groups'])
    fig_age = px.line(df_age, x='Age_Group', y='Unemployment_Rate', markers=True, template='plotly_dark')
    fig_age.update_layout(xaxis_title="Age Group", yaxis_title="Unemployment Rate (%)")
    fig_age.update_traces(line_color='#d62728', line_width=3) 
    st.plotly_chart(fig_age, use_container_width=True)

with row2_col2:
    st.subheader("🚻 Unemployment by Gender")
    df_gen = pd.DataFrame(data['gender'])
    fig_gen = px.pie(df_gen, names='Gender', values='Unemployment_Rate', hole=0.5, color_discrete_sequence=['#4C72B0', '#C44E52'], template='plotly_dark')
    fig_gen.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig_gen, use_container_width=True)
