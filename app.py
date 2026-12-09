
import streamlit as st
import pandas as pd
import json
import plotly.express as px

st.set_page_config(page_title="SA Labour Dashboard", layout="wide")

# Custom CSS for KPI cards & Footer
st.markdown("""
<style>
.kpi-container { display: flex; justify-content: space-between; gap: 10px; margin-bottom: 20px; }
.kpi-card { background-color: #1E1E2E; border: 1px solid #4C72B0; border-radius: 10px; padding: 15px; flex: 1; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
.kpi-title { color: #A0A0B0; font-size: 13px; font-weight: 600; text-transform: uppercase; margin-bottom: 5px; }
.kpi-value { color: #4C72B0; font-size: 28px; font-weight: bold; margin: 0; }
.kpi-subtitle { color: #FF6B6B; font-size: 12px; margin-top: 5px; }
.footer { text-align: center; color: #888; font-size: 12px; padding-top: 30px; padding-bottom: 20px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    with open('dashboard_data.json', 'r') as f:
        return pd.DataFrame(json.load(f))

df_raw = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("🎛️ Dashboard Filters")

st.sidebar.subheader("Province")
all_provinces = sorted(df_raw['Province'].unique())
selected_provinces = [prov for prov in all_provinces if st.sidebar.checkbox(prov, value=True)]

st.sidebar.subheader("Gender")
all_genders = sorted(df_raw['Gender'].unique())
selected_genders = [gen for gen in all_genders if st.sidebar.checkbox(gen, value=True)]

st.sidebar.subheader("Population Group")
all_races = sorted(df_raw['Race'].unique())
selected_races = [race for race in all_races if st.sidebar.checkbox(race, value=True)]

# Apply filters
df = df_raw[
    (df_raw['Province'].isin(selected_provinces)) & 
    (df_raw['Gender'].isin(selected_genders)) &
    (df_raw['Race'].isin(selected_races))
]

if df.empty:
    st.warning("Please select at least one checkbox from the sidebar.")
    st.stop()

# Helper function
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

# --- KPI CALCULATIONS ---
overall_rate = get_rate(df)
age_groups = pd.cut(df['Age'], bins=[15, 24, 34, 44, 54, 64], labels=["15-24", "25-34", "35-44", "45-54", "55-64"])
youth_rate = get_rate(df[age_groups == "15-24"])
prov_rates = df.groupby('Province').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False)
highest_prov = prov_rates.iloc[0] if not prov_rates.empty else {'Province': 'N/A', 'Rate': 0}
female_rate = get_rate(df[df['Gender'] == 'Female'])
total_lf = df[df["Status"].isin(["Employed", "Unemployed"])]['Weight'].sum() / 1000000

# Render 5 KPI Cards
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
st.divider()

# --- ROW 1: 3 Charts ---
row1_col1, row1_col2, row1_col3 = st.columns(3)

with row1_col1:
    st.subheader("📍 By Province")
    fig_prov = px.bar(prov_rates.sort_values('Rate', ascending=True), x='Rate', y='Province', orientation='h', color='Rate', color_continuous_scale='Reds', text_auto='.1f', template='plotly_dark')
    fig_prov.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_prov, use_container_width=True)

with row1_col2:
    st.subheader("👶 By Age Group")
    age_rates = df.groupby(age_groups, observed=False).apply(get_rate).reset_index(name='Rate')
    age_rates.columns = ['Age Group', 'Rate']
    fig_age = px.line(age_rates, x='Age Group', y='Rate', markers=True, template='plotly_dark')
    fig_age.update_layout(xaxis_title="", yaxis_title="Rate (%)", margin=dict(l=0, r=0, t=30, b=0))
    fig_age.update_traces(line_color='#d62728', line_width=3) 
    st.plotly_chart(fig_age, use_container_width=True)

with row1_col3:
    st.subheader("🚻 By Gender")
    gender_rates = df.groupby('Gender').apply(get_rate).reset_index(name='Rate')
    fig_gen = px.pie(gender_rates, names='Gender', values='Rate', hole=0.5, color_discrete_sequence=['#4C72B0', '#C44E52'], template='plotly_dark')
    fig_gen.update_layout(margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_gen, use_container_width=True)

# --- ROW 2: 3 Charts ---
row2_col1, row2_col2, row2_col3 = st.columns(3)

with row2_col1:
    st.subheader("🎓 By Education")
    edu_rates = df.groupby('Education').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=True).head(5)
    fig_edu = px.bar(edu_rates, x='Rate', y='Education', orientation='h', color='Rate', color_continuous_scale='Blues', text_auto='.1f', template='plotly_dark')
    fig_edu.update_layout(yaxis_title="", xaxis_title="Rate (%)", coloraxis_showscale=False, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_edu, use_container_width=True)

with row2_col2:
    st.subheader("👥 By Population Group")
    race_rates = df.groupby('Race').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False).head(5)
    fig_race = px.bar(race_rates, x='Race', y='Rate', color='Rate', color_continuous_scale='Purples', text_auto='.1f', template='plotly_dark')
    fig_race.update_layout(xaxis_title="", yaxis_title="Rate (%)", coloraxis_showscale=False, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_race, use_container_width=True)

with row2_col3:
    st.subheader("🏢 By Employment Sector")
    df_sector = df[df['Sector'] != 'Nan']
    sector_rates = df_sector.groupby('Sector').apply(get_rate).reset_index(name='Rate').sort_values('Rate', ascending=False).head(6)
    fig_sector = px.bar(sector_rates, x='Sector', y='Rate', color='Rate', color_continuous_scale='Greens', text_auto='.1f', template='plotly_dark')
    fig_sector.update_layout(xaxis_title="", yaxis_title="Rate (%)", coloraxis_showscale=False, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_sector, use_container_width=True)

st.divider()

# --- NEW: RAW DATA TABLE & DOWNLOAD BUTTON ---
st.subheader("📊 Detailed Provincial Data Table")
st.markdown("This table shows the exact weighted numbers behind the charts above, based on your sidebar filters.")

# Calculate the aggregate table
table_data = df.groupby('Province').apply(lambda x: pd.Series({
    'Employed (Millions)': x.loc[x['Status'] == 'Employed', 'Weight'].sum() / 1e6,
    'Unemployed (Millions)': x.loc[x['Status'] == 'Unemployed', 'Weight'].sum() / 1e6,
    'Unemployment Rate (%)': get_rate(x)
})).reset_index()

# Format the numbers to look clean (2 decimal places)
table_data['Employed (Millions)'] = table_data['Employed (Millions)'].round(2)
table_data['Unemployed (Millions)'] = table_data['Unemployed (Millions)'].round(2)
table_data['Unemployment Rate (%)'] = table_data['Unemployment Rate (%)'].round(1)

# Display the table
st.dataframe(table_data.sort_values('Unemployment Rate (%)', ascending=False), use_container_width=True, hide_index=True)

# Add a Download Button
csv = table_data.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Data as CSV",
    data=csv,
    file_name='sa_labour_data_filtered.csv',
    mime='text/csv',
)

# --- FOOTER ---
st.markdown('<div class="footer">Built with ❤️ using Python, Streamlit & Plotly | Data from Statistics South Africa</div>', unsafe_allow_html=True)
