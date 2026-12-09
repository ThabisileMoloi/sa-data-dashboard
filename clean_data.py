
import pandas as pd
import json

def main():
    print("1. Loading data...")
    df = pd.read_csv("data/qlfs-2025-03.csv", low_memory=False, encoding="latin-1")
    
    print("2. Cleaning data...")
    
    # Find the exact race column name
    race_col = None
    for col in ['Q15POPULATION', 'Q15POPULATION2', 'Race', 'Population']:
        if col in df.columns:
            race_col = col
            break
            
    print(f"Found race column: {race_col}")
    
    # Keep columns (using the found race column)
    cols_to_keep = ['Status', 'Weight', 'Province', 'Q13GENDER', 'Q14AGE', 'Q17EDUCATION', 'Q24APDWRK']
    if race_col:
        cols_to_keep.append(race_col)
        
    existing_cols = [c for c in cols_to_keep if c in df.columns]
    df = df[existing_cols].dropna(subset=['Status', 'Province', 'Q13GENDER', 'Q14AGE'])
    
    df = df[df['Q14AGE'].between(15, 64)]

    # Rename columns
    rename_dict = {
        'Q13GENDER': 'Gender', 
        'Q14AGE': 'Age', 
        'Q17EDUCATION': 'Education',
        'Q24APDWRK': 'Sector'
    }
    if race_col:
        rename_dict[race_col] = 'Race'
        
    df = df.rename(columns=rename_dict)
    
    # Clean up text
    df['Education'] = df['Education'].astype(str).str.title()
    df['Sector'] = df['Sector'].astype(str).str.title()
    if 'Race' in df.columns:
        df['Race'] = df['Race'].astype(str).str.title()
    else:
        df['Race'] = 'Unknown'

    print("3. Exporting raw data...")
    records = df.to_dict(orient='records')
    with open('dashboard_data.json', 'w') as f:
        json.dump(records, f)
        
    print("✅ Success! Data exported.")

if __name__ == "__main__":
    main()
