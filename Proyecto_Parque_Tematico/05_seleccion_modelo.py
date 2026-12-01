import pandas as pd
import numpy as np
import joblib

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Variable objetivo: tiempo máximo de espera en minutos
target = "WAIT_TIME_MAX"

# Variables usadas para realizar la predicción
variables = [
    "YEAR",
    "MONTH",
    "DAY",
    "HOUR",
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

columnas = variables + [target]


def cargar_muestra_distribuida(archivo, columnas, registros_por_bloque):
    """
    Lee el archivo en bloques y extrae una muestra de cada bloque.
    Así se utilizan datos de distintos periodos y no solo las primeras filas.
    """
    muestras = []

    for numero_bloque, bloque in enumerate(
        pd.read_csv(archivo, usecols=columnas, chunksize=50000)
    ):
        cantidad = min(registros_por_bloque, len(bloque))

        muestra = bloque.sample(
            n=cantidad,
            random_state=42 + numero_bloque
        )

        muestras.append(muestra)

    return pd.concat(muestras, ignore_index=True)


print("Cargando muestra distribuida de entrenamiento...")
train = cargar_muestra_distribuida(
    "train_parque_tematico.csv",
    columnas,
    registros_por_bloque=5000
)

print("Cargando muestra distribuida de validación...")
validacion = cargar_muestra_distribuida(
    "validacion_parque_tematico.csv",
    columnas,
    registros_por_bloque=5000
)

X_train = train[variables]
y_train = train[target]

X_val = validacion[variables]
y_val = validacion[target]

print("\n--- DATOS UTILIZADOS ---")
print(f"Entrenamiento: {X_train.shape}")
print(f"Validación: {X_val.shape}")

# Modelo base: predice el promedio histórico
modelo_base = DummyRegressor(strategy="mean")
modelo_base.fit(X_train, y_train)
pred_base = modelo_base.predict(X_val)

# Modelo de Machine Learning
modelo = HistGradientBoostingRegressor(
    learning_rate=0.10,
    max_iter=200,
    max_leaf_nodes=63,
    l2_regularization=1.0,
    random_state=42
)

print("\nEntrenando el modelo de Machine Learning...")
modelo.fit(X_train, y_train)

pred_modelo = modelo.predict(X_val)


def mostrar_metricas(nombre, y_real, prediccion):
    mae = mean_absolute_error(y_real, prediccion)
    rmse = np.sqrt(mean_squared_error(y_real, prediccion))
    r2 = r2_score(y_real, prediccion)

    print(f"\n--- {nombre} ---")
    print(f"MAE: {mae:.4f} minutos")
    print(f"RMSE: {rmse:.4f} minutos")
    print(f"R²: {r2:.6f}")

    return mae, rmse, r2


mae_base, rmse_base, r2_base = mostrar_metricas(
    "MODELO BASE",
    y_val,
    pred_base
)

mae_modelo, rmse_modelo, r2_modelo = mostrar_metricas(
    "MODELO HISTGRADIENTBOOSTING",
    y_val,
    pred_modelo
)

# Guardar modelo entrenado
joblib.dump(modelo, "modelo_tiempo_espera.pkl")

# Guardar métricas comparativas
resultados = pd.DataFrame({
    "Modelo": ["Modelo base", "HistGradientBoosting"],
    "MAE_minutos": [mae_base, mae_modelo],
    "RMSE_minutos": [rmse_base, rmse_modelo],
    "R2": [r2_base, r2_modelo]
})

resultados.to_csv("resultados_modelos.csv", index=False)

print("\n--- CONCLUSIÓN AUTOMÁTICA ---")
if mae_modelo < mae_base:
    print("El modelo de Machine Learning supera al modelo base.")
else:
    print("El modelo necesita ajustes adicionales.")

print("\nArchivos generados:")
print("- modelo_tiempo_espera.pkl")
print("- resultados_modelos.csv")