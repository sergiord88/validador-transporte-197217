import os
import shutil
import pandas as pd

# Configuración de Pandas
pd.set_option('display.max_colwidth', None)
pd.set_option('display.width', 1000)
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

# Rutas actualizadas
ruta_origen = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE"
ruta_salida = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS"

# Asegurar que existe salida
if not os.path.exists(ruta_salida):
    os.makedirs(ruta_salida)

archivos = [f for f in os.listdir(ruta_origen) if f.endswith(".csv") and "VCM-103" in f and ("_PR" in f or "-PR" in f)]

print(f"Archivos encontrados para procesar: {archivos}")

for archivo in archivos:
    print(f"Procesando {archivo}...")
    ruta_completa_origen = os.path.join(ruta_origen, archivo)
    nombre_archivo, extension = os.path.splitext(archivo)
    ruta_completa_salida = os.path.join(ruta_salida, archivo) 

    # Leer CSV
    df = pd.read_csv(ruta_completa_origen, sep=';', encoding='latin-1', dtype=str)

    # Lógica totviaje (User Request previo)
    totviaje_created = False
    if "totviaje" not in df.columns:
        print("  - Creando columna 'totviaje' temporal.")
        df["totviaje"] = "0"
        totviaje_created = True

    # Datos Teóricos
    data_teorico1 = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;6.50"
    data_teorico2 = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;56.40"
    data_teorico_real = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;62.90"

    columnas = ["idconce", "nulinges", "nulinuser", "idsublinea", "denominasub", "sentido", "longkms"]
    df_teorico1 = pd.DataFrame([data_teorico1.split(";")], columns=columnas)
    df_teorico2 = pd.DataFrame([data_teorico2.split(";")], columns=columnas)
    df_teorico_real = pd.DataFrame([data_teorico_real.split(";")], columns=columnas)

    # Tipos esperados
    tipos_de_datos = {"idconce": object, "nulinges": object, "nulinuser": object, "idsublinea": object,
                      "denominasub": object, "sentido": "int64", "longkms": float}

    # Convertir a tipos correctos para comparación
    for col, dtype in tipos_de_datos.items():
        if col in df.columns:
            df[col] = df[col].astype(dtype)
        df_teorico1[col] = df_teorico1[col].astype(dtype)
        df_teorico2[col] = df_teorico2[col].astype(dtype)
        df_teorico_real[col] = df_teorico_real[col].astype(dtype)

    # Comparación
    columnas_comparar = ["idconce", "nulinges", "nulinuser", "idsublinea", "denominasub", "sentido", "longkms"]
    df_subset = df[columnas_comparar]
    
    # Matches
    matches1 = (df_subset.eq(df_teorico1[columnas_comparar].squeeze()).all(axis=1))
    matches2 = (df_subset.eq(df_teorico2[columnas_comparar].squeeze()).all(axis=1))
    
    print(f"  - Coincimnientos Patrón 1: {matches1.sum()}")
    print(f"  - Coincimnientos Patrón 2: {matches2.sum()}")

    # Actualizar
    if matches1.any():
        df.loc[matches1, columnas_comparar] = df_teorico_real.loc[0, columnas_comparar].values
    if matches2.any():
        df.loc[matches2, columnas_comparar] = df_teorico_real.loc[0, columnas_comparar].values

    # Conversiones numéricas para agrupación
    cols_numeric = ["nexpedi", "kmtsreal", "totviaje"]
    for col in cols_numeric:
        if df[col].dtype == 'object':
             df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
        else:
             df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # Agrupación
    columnas_a_agrupar = [col for col in df.columns if col not in cols_numeric]
    grupo = df.groupby(columnas_a_agrupar)[cols_numeric].sum().reset_index()

    # Formateo Salida
    if "longkms" in grupo.columns:
        grupo["longkms"] = grupo["longkms"].apply(lambda x: f'{x:.2f}' if pd.notnull(x) else x)
    if "kmtsreal" in grupo.columns:
        grupo["kmtsreal"] = grupo["kmtsreal"].apply(lambda x: f'{x:.2f}' if pd.notnull(x) else x)
    if "mes" in grupo.columns:
        grupo["mes"] = pd.to_numeric(grupo["mes"], errors='coerce').fillna(0).astype(int).apply(lambda x: f'{x:02d}')
    if "dia" in grupo.columns:
        grupo["dia"] = pd.to_numeric(grupo["dia"], errors='coerce').fillna(0).astype(int).apply(lambda x: f'{x:02d}')

    # Eliminar totviaje si fue creado
    if totviaje_created and "totviaje" in grupo.columns:
        print("  - Eliminando columna 'totviaje' temporal.")
        grupo = grupo.drop(columns=["totviaje"])

    # Guardar
    grupo = grupo.map(str)
    grupo.to_csv(ruta_completa_salida, index=False, sep=';', encoding='latin-1')
    print(f"  - Guardado en {ruta_completa_salida}")
