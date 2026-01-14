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
    # Mantener nombre original o modificado según preferencia, el usuario dijo "exportarás a ... LP CORREGIDOS"
    # pero el script original ponía "_modificado". Mantendremos el nombre original para entrega limpia o modificado si se prefiere.
    # El prompt anterior decía "pon los ficheros finales aqui...". Usualmente para entrega es nombre original.
    # Pero el script original usaba `_modificado`. Voy a usar nombre original para que sea un producto final válido.
    ruta_completa_salida = os.path.join(ruta_salida, archivo) 

    # Leer CSV
    df = pd.read_csv(ruta_completa_origen, sep=';', encoding='latin-1', dtype=str)

    # Lógica totviaje (User Request previo)
    totviaje_created = False
    if "totviaje" not in df.columns:
        print("  - Creando columna 'totviaje' temporal.")
        df["totviaje"] = "0"
        totviaje_created = True

    # Lógica de Agregación (Corrección 197217 y otros segmentos)
    # Objetivo: Juntar valores de sublinea donde longkms difieren pero son parte del mismo viaje.
    # "longkms" debe ser la suma. "kmtsreal" debe ser la suma.
    
    # 1. Definir columnas numéricas que se van a SUMAR
    # (Incluimos longkms aquí para que se sume 6.50 + 56.40)
    cols_numeric = ["longkms", "nexpedi", "kmtsreal", "totviaje"]
    
    # 2. Convertir a numérico para asegurar suma correcta
    for col in cols_numeric:
        if col in df.columns:
            # Reemplazar comas por puntos si son strings
            if df[col].dtype == 'object':
                 df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
            else:
                 df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # 3. Definir columnas de agrupación (Todas las que NO son numéricas/sumables)
    # Esto agrupará filas que compartan idconce, fecha, idsublinea, etc.
    columnas_a_agrupar = [col for col in df.columns if col not in cols_numeric]
    
    # 4. Realizar Agrupación y Suma
    grupo = df.groupby(columnas_a_agrupar)[cols_numeric].sum().reset_index()

    print(f"  - Filas reducidas de {len(df)} a {len(grupo)} tras agregación.")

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
