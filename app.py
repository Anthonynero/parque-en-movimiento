from html import escape
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Parque en Movimiento",
    page_icon="🎡",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
CARPETA_DATOS = BASE_DIR / "evidencias_punto_8"

RUTA_MODELO = CARPETA_DATOS / "modelo_15min.pkl"
RUTA_DATOS = CARPETA_DATOS / "datos_ficticios_demo.csv"

VARIABLES_MODELO = [
    "ATRACCION",
    "ESPERA_ACTUAL",
    "HORA_OBJETIVO",
    "MINUTO_OBJETIVO",
    "DIA_SEMANA_OBJETIVO",
    "MES_OBJETIVO"
]


# ============================================================
# NOMBRES DE ATRACCIONES EN ESPAÑOL
# ============================================================

# Los nombres en español son solo para la interfaz.
# El modelo recibe los nombres originales en inglés.

NOMBRES_ES = {
    "Aeroplane Ride": "Avioncitos",
    "Bumper Cars": "Carritos chocones",
    "Bungee Jump": "Salto bungee",
    "Circus Train": "Tren del circo",
    "Crazy Bus": "Autobús loco",
    "Crazy Dance": "Baile loco",
    "Dizzy Dropper": "Caída giratoria",
    "Drop Tower": "Torre de caída",
    "Flying Coaster": "Montaña rusa voladora",
    "Free Fall": "Caída libre",
    "Giant Wheel": "Rueda gigante",
    "Giga Coaster": "Montaña rusa gigante",
    "Go-Karts": "Carritos de carrera",
    "Gondola": "Góndolas",
    "Haunted House": "Casa embrujada",
    "Himalaya Ride": "Himalaya",
    "Inverted Coaster": "Montaña rusa invertida",
    "Kiddie Coaster": "Montaña rusa infantil",
    "Log Flume": "Troncos acuáticos",
    "Merry Go Round": "Carrusel",
    "Monorail": "Monorriel",
    "Oz Theatre": "Teatro de Oz",
    "Pirate Ship": "Barco pirata",
    "Power Tower": "Torre de poder",
    "Rapids Ride": "Rápidos acuáticos",
    "Reverse Bungee": "Bungee invertido",
    "Roller Coaster": "Montaña rusa",
    "Scooby Doo": "Scooby-Doo",
    "Skyway": "Teleférico",
    "Sling Shot": "Tirachinas",
    "Spinning Coaster": "Montaña rusa giratoria",
    "Spiral Slide": "Tobogán espiral",
    "Superman Ride": "Aventura Superman",
    "Swing Ride": "Sillas voladoras",
    "Tilt-A-Whirl": "Giro loco",
    "Top Spin": "Giro extremo",
    "Vertical Drop": "Caída vertical",
    "Water Ride": "Aventura acuática",
    "Zipline": "Tirolesa"
}


# ============================================================
# ESTILOS DE LA INTERFAZ
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f3f7fb;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero {
        background: linear-gradient(120deg, #123968, #078991);
        border-radius: 18px;
        padding: 2rem;
        color: white;
        margin-bottom: 1.2rem;
    }

    .hero h1 {
        color: white;
        margin: 0;
        font-size: 2.4rem;
    }

    .hero p {
        color: #e8f7fa;
        font-size: 1.05rem;
        margin: 0.5rem 0 0 0;
    }

    .tarjeta {
        background: #ffffff;
        border: 1px solid #dfe8f2;
        border-radius: 16px;
        padding: 1.3rem;
        margin-bottom: 1rem;
        min-height: 215px;
        box-shadow: 0 4px 14px rgba(30, 60, 90, 0.06);
    }

    .tarjeta h3 {
        color: #17365d;
        font-size: 1.1rem;
        margin: 0 0 0.9rem 0;
    }

    .etiqueta {
        color: #587087;
        font-size: 0.9rem;
    }

    .numero {
        color: #17365d;
        font-size: 2rem;
        font-weight: 700;
        margin: 0.2rem 0 0.8rem 0;
    }

    .estado {
        display: inline-block;
        padding: 0.35rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-top: 0.9rem;
    }

    .verde {
        background-color: #e3f7eb;
        color: #147142;
    }

    .amarillo {
        background-color: #fff3d5;
        color: #8b6000;
    }

    .rojo {
        background-color: #fde7e6;
        color: #a7221c;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# VERIFICAR LOS ARCHIVOS
# ============================================================

if not RUTA_MODELO.exists():
    st.error(
        "No se encontró el modelo en: "
        "evidencias_punto_8/modelo_15min.pkl"
    )
    st.stop()

if not RUTA_DATOS.exists():
    st.error(
        "No se encontró el archivo de demostración: "
        "evidencias_punto_8/datos_ficticios_demo.csv"
    )
    st.stop()


# ============================================================
# CARGAR MODELO Y DATOS FICTICIOS
# ============================================================

@st.cache_resource
def cargar_modelo(ruta):
    return joblib.load(ruta)


@st.cache_data
def cargar_datos(ruta):
    columnas = VARIABLES_MODELO + [
        "INICIO_INTERVALO_OBJETIVO"
    ]

    datos = pd.read_csv(
        ruta,
        usecols=columnas
    )

    datos["INICIO_INTERVALO_OBJETIVO"] = pd.to_datetime(
        datos["INICIO_INTERVALO_OBJETIVO"],
        errors="coerce"
    )

    datos = datos.dropna(
        subset=[
            "ATRACCION",
            "ESPERA_ACTUAL",
            "INICIO_INTERVALO_OBJETIVO"
        ]
    ).copy()

    datos["FECHA"] = (
        datos["INICIO_INTERVALO_OBJETIVO"].dt.date
    )

    return datos


try:
    modelo = cargar_modelo(RUTA_MODELO)
    datos = cargar_datos(RUTA_DATOS)

except Exception as error:
    st.error(f"No se pudo cargar el proyecto: {error}")
    st.stop()

if datos.empty:
    st.error(
        "El archivo de demostración no contiene "
        "registros válidos."
    )
    st.stop()


# ============================================================
# BARRA LATERAL
# ============================================================

fechas_disponibles = sorted(
    datos["FECHA"].unique()
)

with st.sidebar:
    st.markdown("## 🎡 Parque en Movimiento")

    st.caption(
        "Tablero académico de tiempos de espera por atracción."
    )

    st.divider()

    st.markdown("### Selecciona un momento")

    fecha = st.selectbox(
        "Fecha de demostración",
        options=fechas_disponibles,
        format_func=lambda valor: valor.strftime("%d/%m/%Y")
    )

    st.info(
        "Modo demostración: los tiempos de entrada son "
        "ficticios. La página no está conectada a un parque en vivo."
    )

    st.divider()

    st.markdown("### Guía de colores")

    st.markdown(
        """
        🟢 **Espera corta:** hasta 15 minutos

        🟡 **Espera media:** más de 15 y hasta 30 minutos

        🔴 **Espera larga:** más de 30 minutos
        """
    )

    st.caption(
        "Los rangos son visuales y provisionales; "
        "no son alertas personalizadas por atracción."
    )


# ============================================================
# CABECERA
# ============================================================

st.markdown(
    """
    <div class="hero">
        <h1>🎡 Parque en Movimiento</h1>
        <p>
            Consulta las atracciones y estima su tiempo de espera
            para el siguiente intervalo de 15 minutos.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.warning(
    "DEMOSTRACIÓN CON DATOS FICTICIOS: los tiempos de entrada "
    "fueron generados para esta prueba. Las predicciones no "
    "representan colas actuales de un parque real."
)


# ============================================================
# SELECCIÓN DE HORA
# ============================================================

datos_fecha = datos.loc[
    datos["FECHA"] == fecha
].copy()

horas_disponibles = sorted(
    datos_fecha["INICIO_INTERVALO_OBJETIVO"]
    .dropna()
    .unique()
)

if not horas_disponibles:
    st.info("No hay horarios disponibles para esta fecha.")
    st.stop()

hora = st.select_slider(
    "Hora de inicio del intervalo a estimar",
    options=horas_disponibles,
    format_func=lambda valor: pd.Timestamp(valor).strftime("%H:%M")
)

inicio = pd.Timestamp(hora)
fin = inicio + pd.Timedelta(minutes=15)

datos_momento = datos_fecha.loc[
    datos_fecha["INICIO_INTERVALO_OBJETIVO"] == inicio
].copy()

if datos_momento.empty:
    st.info("No hay atracciones para ese horario.")
    st.stop()


# ============================================================
# GENERAR PREDICCIONES
# ============================================================

try:
    predicciones = modelo.predict(
        datos_momento[VARIABLES_MODELO]
    )

    datos_momento["PREDICCION"] = np.maximum(
        predicciones,
        0
    )

except Exception as error:
    st.error(f"No se pudo generar la predicción: {error}")
    st.stop()

datos_momento["NOMBRE_ES"] = (
    datos_momento["ATRACCION"]
    .map(NOMBRES_ES)
    .fillna(datos_momento["ATRACCION"])
)

datos_momento = datos_momento.sort_values(
    "PREDICCION"
).reset_index(drop=True)


# ============================================================
# INDICADORES GENERALES
# ============================================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Atracciones en la demostración",
    len(datos_momento)
)

col2.metric(
    "Fecha de demostración",
    inicio.strftime("%d/%m/%Y")
)

col3.metric(
    "Intervalo estimado",
    f"{inicio.strftime('%H:%M')} – {fin.strftime('%H:%M')}"
)

st.caption(
    "Cada tarjeta muestra una espera anterior ficticia "
    "y la predicción para el intervalo seleccionado."
)

st.divider()


# ============================================================
# BUSCADOR
# ============================================================

busqueda = st.text_input(
    "Buscar atracción",
    placeholder="Por ejemplo: montaña rusa, carrusel o tirolesa"
)

if busqueda:
    datos_momento = datos_momento.loc[
        datos_momento["NOMBRE_ES"].str.contains(
            busqueda,
            case=False,
            na=False,
            regex=False
        )
    ]

if datos_momento.empty:
    st.info("No se encontraron atracciones con ese nombre.")
    st.stop()


# ============================================================
# ESTADOS VISUALES
# ============================================================

def obtener_estado(tiempo):
    if tiempo <= 15:
        return "Espera corta", "verde"

    if tiempo <= 30:
        return "Espera media", "amarillo"

    return "Espera larga", "rojo"


# ============================================================
# TARJETAS
# ============================================================

st.markdown("### 🎠 Atracciones")

columnas = st.columns(3)

for posicion, (_, fila) in enumerate(datos_momento.iterrows()):
    estado, clase = obtener_estado(fila["PREDICCION"])

    nombre_seguro = escape(
        str(fila["NOMBRE_ES"])
    )

    tarjeta = (
        f'<div class="tarjeta">'
        f'<h3>🎢 {nombre_seguro}</h3>'
        f'<div class="etiqueta">'
        f'Espera estimada para el siguiente intervalo'
        f'</div>'
        f'<div class="numero">'
        f'{fila["PREDICCION"]:.1f} min'
        f'</div>'
        f'<div class="etiqueta">'
        f'Espera anterior simulada: '
        f'<strong>{fila["ESPERA_ACTUAL"]:.1f} min</strong>'
        f'</div>'
        f'<span class="estado {clase}">{estado}</span>'
        f'</div>'
    )

    with columnas[posicion % 3]:
        st.markdown(
            tarjeta,
            unsafe_allow_html=True
        )


# ============================================================
# NOTAS FINALES
# ============================================================

st.divider()

st.caption(
    "Los colores representan rangos provisionales "
    "basados en la espera estimada."
)

st.caption(
    "Los tiempos de entrada son ficticios y se generaron "
    "únicamente para demostrar la interfaz."
)

st.caption(
    "El modelo fue entrenado con datos históricos. "
    "No está conectado a un parque en tiempo real."
)

st.caption(
    "Las predicciones son estimaciones y no garantizan "
    "el tiempo de espera real."
)