import pandas as pd
import os

source_path = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE\VCM-103_2026_02_PR.csv"
output_path = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS\VCM-103_2026_02_PR.csv"

if not os.path.exists(output_path):
    print("Output file not found!")
    exit(1)

try:
    df_source = pd.read_csv(source_path, sep=';', encoding='latin-1', dtype=str)
    df_output = pd.read_csv(output_path, sep=';', encoding='latin-1', dtype=str)
    
    # 1. Check Column Order
    # Note: source might have totviaje missing, output has it removed if created.
    # We check if output order follows source order for the columns present in both.
    source_cols = [c for c in df_source.columns]
    output_cols = [c for c in df_output.columns]
    
    print(f"Source cols: {len(source_cols)}")
    print(f"Output cols: {len(output_cols)}")
    
    # Check if output columns are in the same relative order as source
    common_cols = [c for c in source_cols if c in output_cols]
    output_common = [c for c in output_cols if c in source_cols]
    
    if common_cols == output_common:
        print("SUCCESS: Column order verified.")
    else:
        print("FAIL: Column order mismatch!")
        print(f"Expected relative: {common_cols}")
        print(f"Got: {output_common}")
        
    # 2. Check longkms for 197217
    subset = df_output[df_output['idsublinea'] == '197217']
    print(f"Found {len(subset)} rows for 197217 in output")
    
    if not subset.empty:
        unique_kms = subset['longkms'].unique()
        print(f"Unique longkms values: {unique_kms}")
        
        if len(unique_kms) == 1 and unique_kms[0] == '62.90':
             print("SUCCESS: longkms is strictly 62.90")
        else:
             print(f"FAIL: Expected only '62.90', got {unique_kms}")
             
    else:
        print("FAIL: No rows with idsublinea 197217 found!")

except Exception as e:
    print(f"Error: {e}")
