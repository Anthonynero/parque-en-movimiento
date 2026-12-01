import pandas as pd
from pathlib import Path

# Buscar el archivo CSV dentro de la carpeta del proyecto
archivos_csv = list(Path(".").glob("*.csv"))

if not archivos_csv:
    print("No se encontró ningún archivo CSV en esta carpeta.")
else:
    archivo = archivos_csv[0]
    print(f"Archivo encontrado: {archivo.name}")

    # Cargar una muestra para verificar la estructura sin consumir demasiada memoria
    df = pd.read_csv(archivo, nrows=10000)

    print("\n--- PRIMERAS 5 FILAS ---")
    print(df.head())

    print("\n--- DIMENSIONES DE LA MUESTRA ---")
    print(df.shape)

    print("\n--- COLUMNAS Y TIPOS DE DATOS ---")
    print(df.dtypes)

    print("\n--- VALORES NULOS POR COLUMNA ---")
    print(df.isnull().sum())

    print("\n--- REGISTROS DUPLICADOS EN LA MUESTRA ---")
    print(df.duplicated().sum())