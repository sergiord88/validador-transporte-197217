import pandas as pd

source_path = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE\VCM-103_2026_02_PR.csv"
try:
    df = pd.read_csv(source_path, sep=';', encoding='latin-1', dtype=str)
    
    subset = df[df['idsublinea'] == '197217']
    print(f"Total rows for 197217: {len(subset)}")
    print(f"Unique dates: {len(subset[['dia','mes','anio']].drop_duplicates())}")
    
    print("\nUnique values per column in subset:")
    for col in subset.columns:
        unique_vals = subset[col].unique()
        if len(unique_vals) > 1:
            print(f"  {col}: {unique_vals}")
            
    # Check specific dates where expected merge might fail
    # Group by date and count rows
    counts = subset.groupby(['dia','mes','anio']).size()
    print("\nRows per date (sample):")
    print(counts.head().to_string())
    print(f"Dates with > 1 row: {(counts > 1).sum()}")
    print(f"Dates with 1 row: {(counts == 1).sum()}")
    
    # Show example of date with 2 rows vs 1 row
    if (counts > 1).any():
        date_multi = counts[counts > 1].index[0]
        print(f"\nExample Date with Multiple Rows {date_multi}:")
        print(subset[(subset['dia']==date_multi[0]) & (subset['mes']==date_multi[1])].to_string())
        
    if (counts == 1).any():
        date_single = counts[counts == 1].index[0]
        print(f"\nExample Date with Single Row {date_single}:")
        print(subset[(subset['dia']==date_single[0]) & (subset['mes']==date_single[1])].to_string())

except Exception as e:
    print(f"Error: {e}")
