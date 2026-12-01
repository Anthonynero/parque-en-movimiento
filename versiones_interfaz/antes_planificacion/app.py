from html import escape
from pathlib import Path
import unicodedata
import json
import base64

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


@st.cache_data
def recurso_base64(ruta):
    return base64.b64encode(Path(ruta).read_bytes()).decode("ascii")


# ============================================================
# ESTILOS DE LA INTERFAZ
# ============================================================

st.markdown("""
<style>
.stApp {background: #f7f8fc; color: #172b48;}
.block-container {max-width: 1280px; padding-top: 2rem; padding-bottom: 3rem;}
[data-testid="stSidebar"] {background: #edf2f8;}
h1, h2, h3 {letter-spacing: -.035em;}
.hero {position:relative; overflow:hidden; background:linear-gradient(115deg,#162d55,#285b80 65%,#287c85); border-radius:26px; padding:2.5rem; color:white; margin-bottom:1.2rem;}
.hero::after {content:"🎡"; position:absolute; right:2rem; bottom:-2.5rem; font-size:12rem; opacity:.14; transform:rotate(-12deg); pointer-events:none;}
.hero h1 {color:white; margin:.4rem 0; font-size:clamp(2rem,4vw,3.4rem); line-height:1.15; max-width:800px;}
.hero p {color:#e3eff9; max-width:650px; font-size:1.05rem; line-height:1.7; margin:.7rem 0;}
.hero .eyebrow {font-size:.78rem; font-weight:700; letter-spacing:.16em; color:#bdeee8; text-transform:uppercase;}
.hero .pill {display:inline-block; border:1px solid #89b2c4; border-radius:99px; padding:.35rem .8rem; font-size:.8rem; margin-top:.6rem;}
.moment {display:flex; flex-wrap:wrap; gap:1rem 2rem; padding:1.2rem 1.5rem; background:#fff; border:1px solid #dce4ee; border-radius:18px; margin:1rem 0;}
.moment span {font-size:.8rem; color:#52647d; display:block; margin-bottom:.25rem;}
.moment strong {font-size:1.1rem; color:#172b48;}
.cards {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1.1rem; margin:1rem 0 2rem;}
.tarjeta {background:white; border:1px solid #dce4ee; border-radius:20px; overflow:hidden; box-shadow:0 5px 18px #172b4807;}
.card-body {padding:1.35rem;}
.card-top {display:flex; align-items:center; justify-content:space-between; gap:.5rem; margin-bottom:1.1rem;}
.ride-icon {font-size:1.7rem; background:#f1f4fb; border-radius:13px; padding:.4rem .6rem;}
.tarjeta h3 {color:#172b48; font-size:1.15rem; margin:0 0 1.2rem; min-height:2.8rem; line-height:1.4;}
.etiqueta {color:#52647d; font-size:.85rem;}
.numero {color:#172b48; font-size:2.8rem; font-weight:800; letter-spacing:-.05em; line-height:1.3; margin:.2rem 0 1rem;}
.numero small {font-size:1rem; font-weight:500; letter-spacing:0; color:#52647d;}
.previous {border-top:1px solid #e7ecf3; padding-top:1rem; display:flex; justify-content:space-between; flex-wrap:wrap; gap:.4rem; color:#52647d; font-size:.85rem;}
.previous strong {color:#172b48;}
.estado {display:inline-block; padding:.35rem .65rem; border-radius:99px; font-size:.75rem; font-weight:700; white-space:nowrap;}
.verde {background:#e1f5eb; color:#176340;}
.amarillo {background:#fff1cf; color:#795100;}
.rojo {background:#fce5e8; color:#9f2841;}
.card-foot {padding:.65rem 1.35rem; background:#f7f9fc; color:#52647d; font-size:.75rem;}
@media(max-width:1000px) {.cards {grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:600px) {.cards {grid-template-columns:1fr;} .hero {padding:1.5rem;} .hero::after {font-size:9rem;right:-2rem;} .block-container {padding-left:1rem;padding-right:1rem;} .moment {padding:1rem;} .tarjeta h3 {min-height:0;}}

.hero {background:linear-gradient(120deg,#29245f,#374b9c 60%,#087c89); border-bottom:5px solid #ffbf69;}
.hero::after {animation:feria 18s ease-in-out infinite;}
@keyframes feria {0%,100% {transform:rotate(-12deg) translateY(0);} 50% {transform:rotate(12deg) translateY(-10px);}}
@media(prefers-reduced-motion:reduce) {.hero::after {animation:none;}}
.ride-art {display:block; width:100%; height:150px; object-fit:cover; background:#eaf4ff;}
.reference {font-size:.72rem; color:#52647d; padding:.4rem 1.35rem 0;}
.description {font-size:.85rem; color:#52647d; line-height:1.6; margin:1rem 0 0;}
.recommendations {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; margin:1rem 0 2rem;}
.recommendation {background:#edf8f3; border:1px solid #b5daca; border-radius:18px; padding:1.2rem; color:#174c3d;}
.recommendation h3 {font-size:1rem; color:#174c3d; margin:.5rem 0;}
.recommendation strong {font-size:1.7rem;}
@media(max-width:600px) {.recommendations {grid-template-columns:1fr;}}

.stApp {background:radial-gradient(ellipse at 5% 0%,#fff0da,transparent 45%),#f7f8fc;}
.hero {min-height:300px; display:flex; flex-direction:column; justify-content:center; background-position:center; background-size:cover;}
.hero::after {content:"✦"; color:#ffd27e; font-size:7rem; opacity:.8; bottom:0;}
.hero h1 {max-width:640px; text-shadow:0 2px 20px #0005;}
.demo-note {padding:.8rem 1rem; background:#fff5df; border:1px solid #ead7aa; border-radius:12px; color:#684713; font-size:.85rem; line-height:1.5; margin:.8rem 0;}
.card-body {padding:1rem 1.1rem;}
.tarjeta h3 {min-height:0; margin:0 0 .5rem;}
.card-top {margin-bottom:.65rem;}
.numero {font-size:2.2rem; margin:.2rem 0 .65rem;}
.ride-art {width:100% !important; height:135px !important; object-fit:cover !important;}
.previous {padding-top:.65rem;}
.card-foot {padding:.5rem 1.1rem;}
.description {margin:.5rem 0 0;font-size:.78rem;}
@media(max-width:600px) {.hero {min-height:270px;} .ride-art {height:155px !important;}}
</style>
""", unsafe_allow_html=True)


foto_portada = BASE_DIR / "assets" / "fotos" / "montana.jpg"
if foto_portada.exists():
    fondo = recurso_base64(str(foto_portada))
    st.markdown('<style>.hero {background-image:linear-gradient(90deg,rgba(20,27,58,.94),rgba(20,27,58,.35)),url("data:image/jpeg;base64,' + fondo + '");}</style>', unsafe_allow_html=True)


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
        "Explora las atracciones y compara sus esperas estimadas."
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
        <div class="eyebrow">🎡 Parque en Movimiento</div><h1>Tu próxima aventura empieza aquí.</h1>
        <p>
            Explora las atracciones, compara las esperas estimadas y
            descubre cómo funciona nuestra demostración.
        </p>
        <span class="pill">Modo demostración · Estimaciones a 15 minutos</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown('<div class="demo-note"><b>🎟️ Estás explorando una demostración.</b> '
            'Usa entradas ficticias; no muestra colas actuales ni garantiza tiempos de espera.</div>', unsafe_allow_html=True)
with st.expander("¿Puedo consultar una visita futura?"):
    st.write("Todavía no. Esta versión necesita la espera del período anterior, que no se conoce "
             "para una visita futura. Por eso solo puedes explorar las fechas de demostración. "
             "La planificación anticipada requiere otro modelo, pendiente de validación.")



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

hora = st.selectbox(
    "Hora del período de demostración",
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

def obtener_estado(tiempo):
    # Rangos visuales sobre el valor sin redondear, como en la versión original.
    if tiempo <= 15:
        return "Espera corta", "verde"
    if tiempo <= 30:
        return "Espera media", "amarillo"
    return "Espera larga", "rojo"


def normalizar_busqueda(texto):
    return "".join(
        caracter for caracter in unicodedata.normalize("NFD", str(texto).casefold())
        if unicodedata.category(caracter) != "Mn"
    ).strip()


@st.cache_data
def cargar_catalogo(contenido):
    catalogo = json.loads(contenido)
    if not isinstance(catalogo, dict):
        raise ValueError("El catálogo debe ser un objeto JSON.")
    return catalogo


try:
    catalogo = cargar_catalogo((BASE_DIR / "catalogo_atracciones.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    catalogo = {}
    st.warning("No se pudo leer el catálogo. Se mostrarán solo los tiempos y nombres de la demo.")


def informacion_atraccion(nombre):
    info = catalogo.get(nombre, {})
    return info if isinstance(info, dict) else {}


def ilustracion_atraccion(info):
    # Lista explícita: el catálogo no puede cargar rutas arbitrarias.
    tipo = info.get("ilustracion", "parque")
    if tipo not in {"parque", "montana", "carrusel", "agua"}:
        tipo = "parque"
    foto = info.get("foto", "")
    if foto in {"montana", "rueda", "carrusel"}:
        ruta_foto = BASE_DIR / "assets" / "fotos" / f"{foto}.jpg"
        if ruta_foto.exists():
            contenido = recurso_base64(str(ruta_foto))
            return f'<img class="ride-art" loading="lazy" src="data:image/jpeg;base64,{contenido}" alt="Foto referencial de {foto}; no representa esta atracción específica">'
    ruta = BASE_DIR / "assets" / "atracciones" / f"{tipo}.svg"
    try:
        contenido = recurso_base64(str(ruta))
    except OSError:
        return ''
    return f'<img class="ride-art" loading="lazy" src="data:image/svg+xml;base64,{contenido}" alt="Ilustración referencial; no representa un juego real específico">'


def detalles_referenciales(info):
    lineas = []
    for campo, etiqueta in [("categoria", ""), ("descripcion", ""), ("modalidad", "Modalidad: ")]:
        valor = str(info.get(campo) or "").strip()
        if valor and valor.casefold() != "sin información":
            lineas.append(escape(etiqueta + valor))
    return '<div class="description">' + '<br>'.join(lineas) + '</div>' if lineas else ''


def texto_referencial(info, campo):
    return escape(str(info.get(campo) or "Sin información"))


total = len(datos_momento)
st.markdown(
    f'<div class="moment"><div><span>Fecha de demostración</span><strong>{inicio:%d/%m/%Y}</strong></div>'
    f'<div><span>Intervalo a estimar</span><strong>{inicio:%H:%M} · {fin:%H:%M}</strong></div>'
    f'<div><span>Atracciones incluidas en la demostración</span><strong>{total} atracciones</strong></div></div>',
    unsafe_allow_html=True,
)
st.caption("La espera estimada corresponde al máximo del período de 15 minutos. "
           "La última espera de la demo es la entrada ficticia del intervalo anterior. "
           "La estimación corresponde al intervalo seleccionado; no garantiza una espera real.")

st.markdown("## ✨ Menor espera estimada")
st.caption("Tres opciones con menor espera máxima estimada para la fecha y el intervalo seleccionados. "
           "Comparación de toda la demostración, antes de aplicar filtros. No garantiza que haya menos cola.")
recomendadas = datos_momento.sort_values(["PREDICCION", "NOMBRE_ES"]).head(3)
resumen = []
for posicion, (_, fila) in enumerate(recomendadas.iterrows(), 1):
    resumen.append(
        f'<article class="recommendation"><span>Opción {posicion} · Estimación</span>'
        f'<h3>{escape(str(fila["NOMBRE_ES"]))}</h3>'
        f'<strong>{fila["PREDICCION"]:.1f} min</strong>'
        f'<div>Máxima estimada · {inicio:%H:%M}–{fin:%H:%M}</div></article>'
    )
st.markdown('<div class="recommendations">' + ''.join(resumen) + '</div>', unsafe_allow_html=True)

st.markdown("## Encuentra tu próxima atracción")
busqueda = st.text_input("Buscar atracción", placeholder="Prueba: montana rusa, carrusel o tirolesa", key="busqueda")
filtro = st.selectbox("Nivel de espera estimada", ["Todas las esperas", "Espera corta", "Espera media", "Espera larga"], key="nivel")
orden = st.selectbox("Ordenar atracciones", ["Menor espera estimada", "Mayor espera estimada", "Nombre de A a Z"], key="orden")

if busqueda.strip():
    consulta = normalizar_busqueda(busqueda)
    datos_momento = datos_momento.loc[
        datos_momento["NOMBRE_ES"].map(normalizar_busqueda).str.contains(consulta, regex=False)
    ]
if filtro != "Todas las esperas":
    datos_momento = datos_momento.loc[
        datos_momento["PREDICCION"].map(lambda valor: obtener_estado(valor)[0]) == filtro
    ]
if orden == "Nombre de A a Z":
    datos_momento = datos_momento.sort_values("NOMBRE_ES", key=lambda serie: serie.map(normalizar_busqueda))
else:
    datos_momento = datos_momento.sort_values("PREDICCION", ascending=orden == "Menor espera estimada")

st.caption(f"{len(datos_momento)} de {total} atracciones · El color indica la espera estimada: "
           "corta ≤ 15 min · media > 15 y ≤ 30 min · larga > 30 min. Rangos provisionales.")
if datos_momento.empty:
    st.info("No hay atracciones con esta búsqueda y este nivel de espera. "
            "Prueba otro nombre o selecciona «Todas las esperas».")
else:
    tarjetas = []
    for _, fila in datos_momento.iterrows():
        estado, clase = obtener_estado(fila["PREDICCION"])
        nombre = escape(str(fila["NOMBRE_ES"]))
        info = informacion_atraccion(str(fila["ATRACCION"]))
        tarjetas.append(
            f'<article class="tarjeta">{ilustracion_atraccion(info)}'
            f'<div class="card-body">'
            f'<div class="card-top">'
            f'<span class="estado {clase}">{estado}</span></div>'
            f'<h3>{nombre}</h3><div class="etiqueta">Espera estimada · {inicio:%H:%M}–{fin:%H:%M}</div>'
            f'<div class="numero">{fila["PREDICCION"]:.1f} <small>min</small></div>'
            f'<div class="previous"><span>Última espera de la demo</span>'
            f'<strong>{fila["ESPERA_ACTUAL"]:.1f} min</strong></div>'
            f'{detalles_referenciales(info)}</div>'
            f'<div class="card-foot">Imagen referencial · Tiempos de demostración</div></article>'
        )
    st.markdown('<div class="cards">' + "".join(tarjetas) + '</div>', unsafe_allow_html=True)

with st.expander("ℹ️ Cómo interpretar esta demostración"):
    st.write("El modelo usa la espera del intervalo anterior y las variables preparadas durante "
             "el entrenamiento para estimar la espera máxima del siguiente intervalo de 15 minutos. "
             "Los nombres se traducen solo en la interfaz; el modelo conserva los nombres originales.")
    st.write("Los tiempos de entrada son ficticios. El modelo fue entrenado con datos históricos "
             "y no está conectado a un parque en tiempo real. Las predicciones no garantizan el tiempo de espera real.")
st.caption("🎡 Parque en Movimiento · Proyecto académico · Demostración sin conexión a colas reales")

with st.expander("Fotografías y créditos"):
    st.caption("Fotos referenciales de otras atracciones; no representan los juegos de un parque asociado. "
               "Las categorías sin una foto verificada conservan una ilustración original.")
    try:
        creditos = json.loads((BASE_DIR / "creditos_imagenes.json").read_text(encoding="utf-8"))
        for credito in creditos:
            st.markdown(f"**{credito['titulo']}** — {credito['autor']}. "
                        f"[{credito['licencia']}]({credito['enlace_licencia']}) · "
                        f"[Origen]({credito['origen']}). {credito['cambios']}")
    except (OSError, ValueError, KeyError):
        st.caption("Consulta el archivo local creditos_imagenes.json para los créditos.")
