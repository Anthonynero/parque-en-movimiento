import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

target = "WAIT_TIME_MAX"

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
    muestras = []

    for numero_bloque, bloque in enumerate(
        pd.read_csv(archivo, usecols=columnas, chunksize=50000)
    ):
        cantidad = min(registros_por_bloque, len(bloque))

        muestra = bloque.sample(
            n=cantidad,
            random_state=100 + numero_bloque
        )

        muestras.append(muestra)

    return pd.concat(muestras, ignore_index=True)


print("Cargando muestra distribuida del conjunto de prueba...")

prueba = cargar_muestra_distribuida(
    "prueba_parque_tematico.csv",
    columnas,
    registros_por_bloque=5000
)

X_prueba = prueba[variables]
y_real = prueba[target]

print("Cargando modelo entrenado...")
modelo = joblib.load("modelo_tiempo_espera.pkl")

print("Realizando predicciones...")
predicciones = modelo.predict(X_prueba)

# Un tiempo de espera no puede ser negativo
predicciones = np.maximum(predicciones, 0)

# Métricas de evaluación
mae = mean_absolute_error(y_real, predicciones)
rmse = np.sqrt(mean_squared_error(y_real, predicciones))
r2 = r2_score(y_real, predicciones)

print("\n--- EVALUACIÓN FINAL CON DATOS DE PRUEBA ---")
print(f"Registros evaluados: {len(prueba)}")
print(f"MAE: {mae:.4f} minutos")
print(f"RMSE: {rmse:.4f} minutos")
print(f"R²: {r2:.6f}")

# Guardar predicciones
resultados = pd.DataFrame({
    "Tiempo_espera_real": y_real,
    "Tiempo_espera_predicho": predicciones,
    "Error_absoluto": abs(y_real - predicciones)
})

resultados.to_csv("predicciones_conjunto_prueba.csv", index=False)

# Gráfico: comparación de 200 registros
muestra_grafico = resultados.sample(
    n=min(200, len(resultados)),
    random_state=42
).reset_index(drop=True)

plt.figure(figsize=(12, 6))
plt.plot(
    muestra_grafico.index,
    muestra_grafico["Tiempo_espera_real"],
    label="Tiempo real",
    color="blue"
)
plt.plot(
    muestra_grafico.index,
    muestra_grafico["Tiempo_espera_predicho"],
    label="Tiempo predicho",
    color="red"
)

plt.title("Comparación entre tiempo de espera real y predicho")
plt.xlabel("Registros de prueba")
plt.ylabel("Tiempo de espera (minutos)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("grafico_predicciones.png", dpi=300)
plt.close()

# Gráfico: distribución de error
plt.figure(figsize=(10, 6))
plt.hist(
    resultados["Error_absoluto"],
    bins=40,
    color="skyblue",
    edgecolor="black"
)

plt.title("Distribución del error absoluto de predicción")
plt.xlabel("Error absoluto (minutos)")
plt.ylabel("Cantidad de registros")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("grafico_errores.png", dpi=300)
plt.close()

print("\nArchivos generados:")
print("- predicciones_conjunto_prueba.csv")
print("- grafico_predicciones.png")
print("- grafico_errores.png")