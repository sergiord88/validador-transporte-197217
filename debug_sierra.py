import pandas as pd
import os

source_path = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE\VCM-103_2026_02_PR.csv"
try:
    df = pd.read_csv(source_path, sep=';', encoding='latin-1', dtype=str)
    print(f"Loaded DataFrame with shape: {df.shape}")
    print("Columns:", df.columns.tolist())
    
    # Check for 'idsublinea' '197217'
    if 'idsublinea' in df.columns:
        subset = df[df['idsublinea'] == '197217']
        print(f"Found {len(subset)} rows with idsublinea '197217'")
        if not subset.empty:
            print("First 5 rows:")
            print(subset.head().to_string())
            
            # Print exact values for one row to compare with theoretical
            row = subset.iloc[0]
            print("\nValues of first matching row:")
            for col in row.index:
                print(f"{col}: '{row[col]}' (type: {type(row[col])})")
        else:
            print("No rows found with idsublinea '197217'")
            
            print("Unique idsublinea values:")
            print(df['idsublinea'].unique())
            
    else:
        print("'idsublinea' column not found")

except Exception as e:
    print(f"Error: {e}")
