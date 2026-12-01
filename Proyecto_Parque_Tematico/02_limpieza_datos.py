import pandas as pd
from pathlib import Path

archivo = Path("dataset_parque_tematico.csv")

print("Cargando el dataset completo. Esto puede demorar unos minutos...")
df = pd.read_csv(archivo, low_memory=False)

print("\n--- REGISTROS Y COLUMNAS ORIGINALES ---")
print(df.shape)

# Conversión de fecha y hora
df["WORK_DATE"] = pd.to_datetime(df["WORK_DATE"], errors="coerce")
df["DEB_TIME"] = pd.to_datetime(df["DEB_TIME"], errors="coerce")
df["FIN_TIME"] = pd.to_datetime(df["FIN_TIME"], errors="coerce")

# Valores nulos antes de la limpieza
nulos_antes = df.isnull().sum().sum()

# Registros duplicados antes de la limpieza
duplicados = df.duplicated().sum()

# Registros con valores negativos no válidos
invalidos = (
    (df["WAIT_TIME_MAX"] < 0) |
    (df["GUEST_CARRIED"] < 0) |
    (df["TOTAL_DAILY_ATTENDANCE"] < 0) |
    (df["CAPACITY"] < 0)
).sum()

print("\n--- CALIDAD DE DATOS ANTES DE LA LIMPIEZA ---")
print(f"Valores nulos encontrados: {nulos_antes}")
print(f"Registros duplicados encontrados: {duplicados}")
print(f"Registros con valores negativos no válidos: {invalidos}")

# Limpieza
df = df.drop_duplicates()

df = df[
    (df["WAIT_TIME_MAX"] >= 0) &
    (df["GUEST_CARRIED"] >= 0) &
    (df["TOTAL_DAILY_ATTENDANCE"] >= 0) &
    (df["CAPACITY"] >= 0)
]

df = df.dropna()

print("\n--- RESULTADO DESPUÉS DE LA LIMPIEZA ---")
print(f"Registros finales: {len(df)}")
print(f"Columnas finales: {len(df.columns)}")
print(f"Valores nulos finales: {df.isnull().sum().sum()}")
print(f"Duplicados finales: {df.duplicated().sum()}")

# Guardar dataset limpio
df.to_csv("dataset_parque_tematico_limpio.csv", index=False)

print("\nArchivo generado correctamente: dataset_parque_tematico_limpio.csv")