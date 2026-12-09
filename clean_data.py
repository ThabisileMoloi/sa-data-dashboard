
import pandas as pd
import json

def main():
    print("1. Loading data...")
    df = pd.read_csv("data/qlfs-2025-03.csv", low_memory=False, encoding="latin-1")
    
    print("2. Cleaning data...")
    # Keep the new columns: Q15POPULATION (Race) and Q24APDWRK (Sector)
    cols_to_keep = ['Status', 'Weight', 'Province', 'Q13GENDER', 'Q14AGE', 'Q17EDUCATION', 'Q15POPULATION', 'Q24APDWRK']
    
    # Check if columns exist to prevent errors
    existing_cols = [c for c in cols_to_keep if c in df.columns]
    df = df[existing_cols].dropna(subset=['Status', 'Province', 'Q13GENDER', 'Q14AGE'])
    
    df = df[df['Q14AGE'].between(15, 64)]

    # Rename columns
    df = df.rename(columns={
        'Q13GENDER': 'Gender', 
        'Q14AGE': 'Age', 
        'Q17EDUCATION': 'Education',
        'Q15POPULATION': 'Race',
        'Q24APDWRK': 'Sector'
    })
    
    # Clean up text
    df['Education'] = df['Education'].astype(str).str.title()
    df['Race'] = df['Race'].astype(str).str.title()
    df['Sector'] = df['Sector'].astype(str).str.title()

    print("3. Exporting raw data...")
    records = df.to_dict(orient='records')
    with open('dashboard_data.json', 'w') as f:
        json.dump(records, f)
        
    print("✅ Success! Data exported with Race and Sector.")

if __name__ == "__main__":
    main()
