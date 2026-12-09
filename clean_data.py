
import pandas as pd
import json
import numpy as np

def main():
    print("1. Loading data...")
    df = pd.read_csv("data/qlfs-2025-03.csv", low_memory=False, encoding="latin-1")
    
    print("2. Cleaning data...")
    # Keep only rows that matter for our dashboard to keep file size small
    cols_to_keep = ['Status', 'Weight', 'Province', 'Q13GENDER', 'Q14AGE', 'Q17EDUCATION']
    df = df[cols_to_keep].dropna(subset=['Status', 'Province', 'Q13GENDER', 'Q14AGE'])
    df = df[df['Q14AGE'].between(15, 64)]

    # Rename columns to make them easier to code with
    df = df.rename(columns={'Q13GENDER': 'Gender', 'Q14AGE': 'Age', 'Q17EDUCATION': 'Education'})
    
    # Clean up education text
    df['Education'] = df['Education'].astype(str).str.title()

    print("3. Exporting raw data for dynamic filtering...")
    # We save this as a JSON so our Streamlit app can filter it in real-time
    records = df.to_dict(orient='records')
    with open('dashboard_data.json', 'w') as f:
        json.dump(records, f)
        
    print("✅ Success! Data exported for interactive dashboard.")

if __name__ == "__main__":
    main()
