import pandas as pd
import numpy as np

archivo = "dataset_parque_tematico_limpio.csv"

print("Cargando dataset limpio...")
df = pd.read_csv(archivo, low_memory=False)

# Convertir fecha y hora
df["WORK_DATE"] = pd.to_datetime(df["WORK_DATE"])
df["DEB_TIME"] = pd.to_datetime(df["DEB_TIME"])

# Crear variables temporales
df["YEAR"] = df["WORK_DATE"].dt.year
df["MONTH"] = df["WORK_DATE"].dt.month
df["DAY"] = df["WORK_DATE"].dt.day
df["HOUR"] = df["DEB_TIME"].dt.hour
df["IS_WEEKEND"] = df["DAY_OF_WEEK"].isin(["Saturday", "Sunday"]).astype(int)

# Crear indicador de utilización de capacidad
df["CAPACITY_UTILIZATION"] = np.where(
    df["CAPACITY"] > 0,
    df["GUEST_CARRIED"] / df["CAPACITY"],
    0
)

# Codificar la atracción con números
df["ATTRACTION_CODE"] = pd.factorize(
    df["ENTITY_DESCRIPTION_SHORT"]
)[0]

# Codificar el día de la semana
orden_dias = {
    "Monday": 1,
    "Tuesday": 2,
    "Wednesday": 3,
    "Thursday": 4,
    "Friday": 5,
    "Saturday": 6,
    "Sunday": 7
}
df["DAY_OF_WEEK_CODE"] = df["DAY_OF_WEEK"].map(orden_dias)

# Convertir valores booleanos a 0 y 1
df["IS_BROKEN"] = df["IS_BROKEN"].astype(int)
df["IS_BLACK_SWAN"] = df["IS_BLACK_SWAN"].astype(int)

# Clasificar el nivel de aglomeración según la asistencia diaria
q1 = df["TOTAL_DAILY_ATTENDANCE"].quantile(0.33)
q2 = df["TOTAL_DAILY_ATTENDANCE"].quantile(0.66)

df["AGGLOMERATION_LEVEL"] = np.select(
    [
        df["TOTAL_DAILY_ATTENDANCE"] <= q1,
        df["TOTAL_DAILY_ATTENDANCE"] <= q2
    ],
    [
        "Baja",
        "Media"
    ],
    default="Alta"
)

# Ordenar cronológicamente
df = df.sort_values("DEB_TIME").reset_index(drop=True)

# División cronológica: 70% entrenamiento, 15% validación y 15% prueba
total = len(df)
indice_train = int(total * 0.70)
indice_validacion = int(total * 0.85)

train = df.iloc[:indice_train]
validacion = df.iloc[indice_train:indice_validacion]
prueba = df.iloc[indice_validacion:]

# Guardar archivos para las siguientes etapas
train.to_csv("train_parque_tematico.csv", index=False)
validacion.to_csv("validacion_parque_tematico.csv", index=False)
prueba.to_csv("prueba_parque_tematico.csv", index=False)

print("\n--- TRANSFORMACIONES REALIZADAS ---")
print("Variables temporales: YEAR, MONTH, DAY, HOUR e IS_WEEKEND")
print("Variable creada: CAPACITY_UTILIZATION")
print("Variables codificadas: ATTRACTION_CODE y DAY_OF_WEEK_CODE")
print("Variables booleanas convertidas a 0 y 1")
print("Variable creada: AGGLOMERATION_LEVEL")

print("\n--- PUNTOS DE CORTE DE AGLOMERACIÓN ---")
print(f"Baja: asistencia menor o igual a {q1:.0f}")
print(f"Media: asistencia mayor a {q1:.0f} y menor o igual a {q2:.0f}")
print(f"Alta: asistencia mayor a {q2:.0f}")

print("\n--- DIVISIÓN DEL DATASET ---")
print(f"Entrenamiento: {len(train)} registros ({len(train) / total * 100:.0f}%)")
print(f"Validación: {len(validacion)} registros ({len(validacion) / total * 100:.0f}%)")
print(f"Prueba: {len(prueba)} registros ({len(prueba) / total * 100:.0f}%)")

print("\nArchivos generados correctamente:")
print("- train_parque_tematico.csv")
print("- validacion_parque_tematico.csv")
print("- prueba_parque_tematico.csv")