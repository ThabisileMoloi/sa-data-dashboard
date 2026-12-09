
import pandas as pd
import json
import numpy as np

# Coordinates for the map
PROVINCE_COORDS = {
    'Eastern Cape': {'lat': -32.2968, 'lon': 26.4194},
    'Free State': {'lat': -28.4541, 'lon': 26.8292},
    'Gauteng': {'lat': -26.2708, 'lon': 28.1123},
    'KwaZulu-Natal': {'lat': -28.5306, 'lon': 30.8958},
    'Limpopo': {'lat': -23.4013, 'lon': 29.4179},
    'Mpumalanga': {'lat': -25.5653, 'lon': 30.5279},
    'North West': {'lat': -25.8560, 'lon': 25.6403},
    'Northern Cape': {'lat': -29.0467, 'lon': 21.8569},
    'Western Cape': {'lat': -33.2278, 'lon': 21.0122}
}

def calculate_unemployment_rate(subset_df):
    lf = subset_df[subset_df["Status"].isin(["Employed", "Unemployed"])]
    totals = lf.groupby("Status")["Weight"].sum()
    employed = totals.get("Employed", 0)
    unemployed = totals.get("Unemployed", 0)
    total_lf = employed + unemployed
    if total_lf == 0: return 0.0
    return (unemployed / total_lf) * 100

def main():
    print("1. Loading data...")
    df = pd.read_csv("data/qlfs-2025-03.csv", low_memory=False, encoding="latin-1")
    
    print("2. Cleaning data...")
    df = df.dropna(subset=['Status'])
    df = df[df['Q14AGE'].between(15, 64)]
    
    print("3. Calculating metrics...")
    overall_rate = calculate_unemployment_rate(df)
    
    # Province (Add coordinates for the map)
    prov_data = df.groupby('Province').apply(calculate_unemployment_rate).reset_index()
    prov_data.columns = ['Province', 'Unemployment_Rate']
    prov_data['lat'] = prov_data['Province'].map(lambda x: PROVINCE_COORDS.get(x, {}).get('lat', 0))
    prov_data['lon'] = prov_data['Province'].map(lambda x: PROVINCE_COORDS.get(x, {}).get('lon', 0))
    prov_data = prov_data.sort_values('Unemployment_Rate', ascending=False)
    
    gender_data = df.groupby('Q13GENDER').apply(calculate_unemployment_rate).reset_index()
    gender_data.columns = ['Gender', 'Unemployment_Rate']
    
    age_bins = [15, 24, 34, 44, 54, 64]
    age_labels = ["15-24", "25-34", "35-44", "45-54", "55-64"]
    df['Age_Group'] = pd.cut(df['Q14AGE'], bins=age_bins, labels=age_labels, right=True)
    age_data = df.groupby('Age_Group', observed=False).apply(calculate_unemployment_rate).reset_index()
    age_data.columns = ['Age_Group', 'Unemployment_Rate']
    
    df['Education_Clean'] = df['Q17EDUCATION'].astype(str).str.title()
    edu_data = df.groupby('Education_Clean').apply(calculate_unemployment_rate).reset_index()
    edu_data.columns = ['Education', 'Unemployment_Rate']
    edu_data = edu_data[edu_data['Unemployment_Rate'] > 0]
    edu_data = edu_data.sort_values('Unemployment_Rate', ascending=False).head(7)

    print("4. Preparing JSON...")
    dashboard_data = {
        "overall_rate": round(overall_rate, 1),
        "provinces": prov_data.to_dict(orient='records'),
        "gender": gender_data.to_dict(orient='records'),
        "age_groups": age_data.to_dict(orient='records'),
        "education": edu_data.to_dict(orient='records')
    }
    
    with open('dashboard_data.json', 'w') as f:
        json.dump(dashboard_data, f, indent=4)
        
    print("✅ Success! Data updated with coordinates.")

if __name__ == "__main__":
    main()
