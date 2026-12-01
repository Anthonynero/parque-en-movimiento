import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler

# Variables que usará el modelo
variables = [
    "DEB_TIME_HOUR",
    "ATTRACTION_CODE",
    "NB_UNITS",
    "GUEST_CARRIED",
    "CAPACITY",
    "ADJUST_CAPACITY",
    "OPEN_TIME",
    "UP_TIME",
    "DOWNTIME",
    "NB_MAX_UNIT",
    "TOTAL_DAILY_ATTENDANCE",
    "temp",
    "humidity",
    "wind_speed",
    "DAY_OF_WEEK_CODE",
    "IS_WEEKEND",
    "IS_BROKEN",
    "IS_BLACK_SWAN",
    "CAPACITY_UTILIZATION"
]

print("Cargando datos de entrenamiento...")
train = pd.read_csv("train_parque_tematico.csv", usecols=variables)

print("Cargando datos de validación...")
validacion = pd.read_csv("validacion_parque_tematico.csv", usecols=variables)

print("Cargando datos de prueba...")
prueba = pd.read_csv("prueba_parque_tematico.csv", usecols=variables)

# El escalador aprende únicamente de los datos de entrenamiento
scaler = StandardScaler()

train_normalizado = scaler.fit_transform(train)
validacion_normalizada = scaler.transform(validacion)
prueba_normalizada = scaler.transform(prueba)

# Guardar el objeto de normalización para usarlo después en el modelo
joblib.dump(scaler, "scaler_parque_tematico.pkl")

print("\n--- NORMALIZACIÓN COMPLETADA ---")
print(f"Cantidad de variables normalizadas: {len(variables)}")
print(f"Entrenamiento normalizado: {train_normalizado.shape}")
print(f"Validación normalizada: {validacion_normalizada.shape}")
print(f"Prueba normalizada: {prueba_normalizada.shape}")

print("\n--- VERIFICACIÓN DE NORMALIZACIÓN ---")
print(f"Promedio de la primera variable normalizada: {train_normalizado[:, 0].mean():.4f}")
print(f"Desviación estándar de la primera variable: {train_normalizado[:, 0].std():.4f}")

print("\nArchivo generado correctamente: scaler_parque_tematico.pkl")