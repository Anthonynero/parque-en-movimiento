from pathlib import Path
import base64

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


# Ambientación decorativa local; no afecta los controles ni la predicción.
css_feria = BASE_DIR / "assets" / "feria.css"
if css_feria.exists():
    st.markdown("<style>" + css_feria.read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)
    bombillas = "<i></i>" * 18
    rueda = ('<svg class="feria-rueda" viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width="2">'
             '<circle cx="100" cy="100" r="78"/><circle cx="100" cy="100" r="68"/>'
             '<circle cx="100" cy="100" r="9"/>'
             '<path d="M100 22v156M22 100h156M45 45l110 110M45 155 155 45"/>'
             '<g fill="currentColor" stroke="none"><circle cx="100" cy="22" r="7"/>'
             '<circle cx="155" cy="45" r="7"/><circle cx="178" cy="100" r="7"/>'
             '<circle cx="155" cy="155" r="7"/><circle cx="100" cy="178" r="7"/>'
             '<circle cx="45" cy="155" r="7"/><circle cx="22" cy="100" r="7"/>'
             '<circle cx="45" cy="45" r="7"/></g></svg>')
    st.markdown('<div class="feria-ambiente" aria-hidden="true">'
                '<div class="feria-resplandor uno"></div><div class="feria-resplandor dos"></div>'
                '<div class="feria-guirnalda">' + bombillas + '</div>'
                '<div class="feria-guirnalda inferior">' + bombillas + '</div>' + rueda +
                '<span class="feria-estrella e1">✦</span><span class="feria-estrella e2">✧</span>'
                '<span class="feria-estrella e3">✦</span></div>', unsafe_allow_html=True)


from planificacion_ui import mostrar

mostrar(NOMBRES_ES)
