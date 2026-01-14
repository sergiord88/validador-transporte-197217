import pandas as pd
import os

output_path = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS\VCM-103_2026_02_PR.csv"

if not os.path.exists(output_path):
    print("Output file not found!")
    exit(1)

try:
    df = pd.read_csv(output_path, sep=';', encoding='latin-1', dtype=str)
    print(f"Loaded output. Shape: {df.shape}")
    
    # Check for idsublinea 197217
    subset = df[df['idsublinea'] == '197217']
    print(f"Found {len(subset)} rows for idsublinea 197217")
    
    if not subset.empty:
        # Check longkms
        unique_kms = subset['longkms'].unique()
        print(f"Unique longkms values: {unique_kms}")
        
        # Check duplication by date/expedition
        # Assuming one expedition per day/time
        # Group by date and check counts
        dates = subset[['dia', 'mes', 'anio']].drop_duplicates()
        print(f"Unique dates: {len(dates)}")
        
        if len(subset) == len(dates):
             print("SUCCESS: 1 row per date (Aggregation worked)")
        else:
             print(f"WARNING: {len(subset)} rows vs {len(dates)} dates. Some days have multiple rows?")
             
        # Inspect first row
        print("First row values:")
        print(subset.iloc[0].to_dict())
        
    else:
        print("FAIL: No rows with idsublinea 197217 found!")

except Exception as e:
    print(f"Error: {e}")
