import sqlite3
import math
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Pokédex", page_icon="🔴", layout="wide")


# 1. Leer los datos y reutilizar las consultas del cuaderno
@st.cache_data
def cargar_datos():
    con = sqlite3.connect("data/pokemon.db")
    pokemon = pd.read_sql("SELECT * FROM pokemon ORDER BY id", con)
    evoluciones = pd.read_sql("""
        SELECT a.id AS numero, a.nombre AS anterior, b.nombre AS evolucion,
               a.generacion, b.total - a.total AS cambio
        FROM pokemon a JOIN pokemon b ON a.id = b.evoluciona_de
        ORDER BY a.nombre, b.nombre
    """, con)
    con.close()
    return pokemon, evoluciones


pokemon, evoluciones = cargar_datos()
nombres = pokemon["nombre"].tolist()
fichas = pokemon.set_index("nombre", drop=False)
# Contar los dos tipos. Por ejemplo, incluir a Bulbasaur en Planta y en Veneno
tipos = pd.concat([pokemon["tipo_1"], pokemon["tipo_2"]]).value_counts()
generaciones = sorted(pokemon["generacion"].unique().tolist())
stats = ["ps", "ataque", "defensa", "at_esp", "def_esp", "velocidad"]
etiquetas = ["PS", "Ataque", "Defensa", "At. especial", "Def. especial", "Velocidad"]
menta = "#94B6A3"
dorado = "#D9B58D"


# 2. Recordar qué ficha se quiere consultar
def abrir_ficha(nombre):
    st.session_state["elegido"] = nombre
    st.session_state["menu"] = "Ficha"


def cambiar_pagina():
    st.session_state["pagina"] = 1
    st.session_state["menu"] = "Colección"


def limpiar_filtros():
    for clave in ["buscar", "filtro_tipo", "filtro_gen", "solo", "rango"]:
        del st.session_state[clave]
    cambiar_pagina()


# 3. Dar formato a las tarjetas y a la cabecera
colores = {
    "Planta": "#607C53", "Veneno": "#896389", "Fuego": "#AB6043",
    "Agua": "#53769A", "Volador": "#776EA0", "Normal": "#80775F",
    "Bicho": "#737B40", "Hielo": "#4F7C7A", "Roca": "#857250",
    "Eléctrico": "#946E2A", "Tierra": "#93674C", "Lucha": "#A2504C",
    "Fantasma": "#69577E", "Dragón": "#625A8F", "Psíquico": "#A65069",
    "Hada": "#956282", "Acero": "#657586", "Siniestro": "#705B4F"
}

st.markdown("""
<style>
.stMainBlockContainer {padding:4rem 3%}
.stApp p, .stApp label {font-size:18px}
.stApp [data-testid="stMetricValue"] p {font-size:34px;font-weight:bold}
.stApp [role="tab"] p {font-weight:600}
.portada {padding:26px 5%;margin-bottom:18px;border-radius:20px;color:white;font-size:19px;
position:relative;overflow:hidden;
background:radial-gradient(ellipse at 78% 110%,#577462,transparent 52%),
linear-gradient(105deg,#244C45,#2E554B 65%,#203D39)}
.portada::before {content:"";position:absolute;inset:0 0 0 38%;pointer-events:none;
background:radial-gradient(#FFFAE92B 1px,transparent 1.5px) 0 0 / 15px 15px;
mask-image:linear-gradient(to right,transparent,#000 64%,#0002)}
.portada img {height:155px;float:right;object-fit:scale-down;image-rendering:pixelated;transform:scale(1.7)}
.portada .bola {width:105px;height:105px;border:6px solid #082424;border-radius:50%;
float:right;transform:rotate(-25deg);margin:24px 0 0 20px;
background:radial-gradient(circle,#fff 15%,#082424 16% 24%,transparent 25%),
linear-gradient(#C36D5B 45%,#082424 45% 55%,#fff 55%)}
@media (max-width:1000px){.portada .bola{display:none}.portada img{height:100px}}
.portada strong {font-size:48px}
[class*="st-key-carta"] button,.st-key-detalle {
border:0;border-radius:20px;padding:15px;position:relative;
background:radial-gradient(circle at 81% 10%,#ffffff09 0 16%,#ffffff21 16% 20%,transparent 20%),
linear-gradient(#091B180E,#091B184D),linear-gradient(135deg,var(--uno),var(--dos))}
[class*="st-key-carta"] button:hover {outline:3px solid #94B6A3}
[class*="st-key-carta"] p,.st-key-detalle p {
text-align:center;color:white;text-shadow:0 2px 4px #0007;font-size:17px}
[class*="st-key-carta"] img,.st-key-detalle img {
display:block;margin:auto;height:155px;max-height:none;max-width:100%;
object-fit:contain;filter:drop-shadow(0 6px 6px #0005)}
[class*="st-key-carta"] strong,.st-key-detalle strong {display:block;font-size:25px}
[class*="st-key-carta"] strong:first-child,.st-key-detalle strong:first-child {
position:absolute;top:10px;left:13px;font-size:16px}
[class*="st-key-carta"] em,.st-key-detalle em {
display:inline-block;font-style:normal;font-weight:bold;background:var(--uno);
border-radius:30px;border:1px solid #fff7;box-shadow:inset 0 0 0 22px #091B181A;padding:3px 12px;margin:6px 2px;font-size:16px}
[class*="st-key-carta"] em+em,.st-key-detalle em+em {background:var(--dos)}
.st-key-detalle img {height:245px}
.st-key-detalle code {background:#0004;color:white;font:16px sans-serif;border-radius:9px}
.versui {position:relative;max-width:380px;margin:auto}
.versui img {display:block;width:100%}
.versui::after {content:"";position:absolute;left:57%;top:74%;transform:translate(-50%,-50%);
width:14px;height:14px;border:3px solid white;box-shadow:0 0 0 2px #0A2222;background:#A2504C;border-radius:50%}
.st-key-mapa {background:#103735;border:1px solid #335451;border-radius:18px;padding:12px}
.st-key-mapa [data-testid="stImage"] {justify-content:center}
.st-key-mapa img {max-height:380px;object-fit:contain;filter:saturate(0.82)}
.st-key-indicadores [data-testid="stMetricValue"] p {font-size:clamp(23px,2.4vw,34px)}
.st-key-indicadores [data-testid="stMetricLabel"] p {font-size:clamp(15px,1.3vw,18px)}
</style>
""", unsafe_allow_html=True)


# Usar una única plantilla para la colección, la ficha y el equipo
def tarjeta(nombre, clave):
    fila = fichas.loc[nombre]
    tipo1 = fila["tipo_1"]
    tipo2 = fila["tipo_2"]
    color1 = colores[tipo1]
    color2 = color1
    texto = f"**#{fila['id']:04d}** ![{nombre}]({fila['imagen']}) **{nombre}** *{tipo1}*"
    if pd.notna(tipo2):
        color2 = colores[tipo2]
        texto += f" *{tipo2}*"

    # Pasar los colores de cada tipo al estilo de la tarjeta usando su clave
    estilo = f".st-key-{clave} {{--uno:{color1};--dos:{color2}}}"
    st.markdown(f"<style>{estilo}</style>", unsafe_allow_html=True)
    if clave == "detalle":
        with st.container(key="detalle"):
            st.markdown(texto)
            st.write(fila["descripcion"])
            st.markdown(f"`Altura {fila['altura_m']} m` `Peso {fila['peso_kg']} kg` "
                        f"`Total {fila['total']}` `Generación {fila['generacion']}`")
    else:
        texto += f"  \nTotal {fila['total']}"
        # Usar la tarjeta completa como botón para abrir la ficha
        st.button(texto, key=clave, width="stretch", on_click=abrir_ficha, args=(nombre,))


# 4. Preparar los gráficos de barras y el radar
plt.style.use("dark_background")


def barras(serie, porcentajes=None):
    fig, ax = plt.subplots(figsize=(7, max(3, len(serie) * 0.39)))
    ax.set_facecolor("#0A2222")
    fig.set_facecolor("#0A2222")
    if porcentajes is None:
        rect = ax.barh(serie.index, serie.values, color=menta, height=0.6)
        ax.bar_label(rect, padding=4, fontsize=12)
        ax.set_xlim(min(0, serie.min() * 1.25), max(1, serie.max() * 1.25))
    else:
        ax.barh(serie.index, 255, color="#234541", height=0.45)
        rect = ax.barh(serie.index, serie.values, color=menta, height=0.45)
        ax.bar_label(rect, padding=4, fontsize=12)
        for i, porcentaje in enumerate(porcentajes):
            ax.text(275, i, f"Supera al {porcentaje:.0%}", va="center", fontsize=11)
        ax.set_xlim(0, 390)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(labelsize=12)
    ax.spines[:].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)


def radar(fila):
    tipo = fila["tipo_1"]
    grupo = pokemon[(pokemon["tipo_1"] == tipo) | (pokemon["tipo_2"] == tipo)]
    valores = fila[stats].tolist()
    medias = grupo[stats].mean().tolist()
    # Repartir las seis estadísticas en el círculo, una cada 60 grados
    angulos = [i * math.pi / 3 for i in range(6)]
    fig, ax = plt.subplots(figsize=(7, 4), subplot_kw={"polar": True})
    fig.set_facecolor("#0A2222")
    ax.set_facecolor("#0A2222")
    ax.set_xticks(angulos, etiquetas, fontsize=11)
    ax.tick_params(axis="x", pad=15)
    ax.tick_params(axis="y", labelsize=8)
    # Repetir el primer punto para cerrar el radar
    angulos.append(0)
    valores.append(valores[0])
    medias.append(medias[0])
    ax.plot(angulos, valores, color=menta, label=fila["nombre"])
    ax.fill(angulos, valores, color=menta, alpha=0.25)
    ax.plot(angulos, medias, "--", color=dorado, label="Media de " + tipo)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)
    st.pyplot(fig)
    plt.close(fig)


# 5. Aplicar los filtros a la colección
st.sidebar.header("Filtros")
st.sidebar.caption("Al filtrar se abre la colección.")
buscar = st.sidebar.text_input("Buscar por nombre", key="buscar", on_change=cambiar_pagina)
tipo = st.sidebar.selectbox("Tipo", ["Todos"] + sorted(tipos.index), key="filtro_tipo", on_change=cambiar_pagina)
gen = st.sidebar.selectbox("Generación", ["Todas"] + generaciones, key="filtro_gen", on_change=cambiar_pagina)
solo = st.sidebar.checkbox("Solo legendarios y míticos", key="solo", on_change=cambiar_pagina)
minimo = int(pokemon["total"].min())
maximo = int(pokemon["total"].max())
bajo, alto = st.sidebar.slider("Total de estadísticas", minimo, maximo,
                               (minimo, maximo), key="rango", on_change=cambiar_pagina)

datos = pokemon[pokemon["nombre"].str.contains(buscar.strip(), case=False, regex=False)]
if tipo != "Todos":
    datos = datos[(datos["tipo_1"] == tipo) | (datos["tipo_2"] == tipo)]
if gen != "Todas":
    datos = datos[datos["generacion"] == gen]
if solo:
    datos = datos[(datos["legendario"] == 1) | (datos["mitico"] == 1)]
datos = datos[datos["total"].between(bajo, alto)]
st.sidebar.write(f"{len(datos)} Pokémon encontrados")
st.sidebar.button("Restablecer filtros", on_click=limpiar_filtros, width="stretch")


# Añadir o quitar un miembro del equipo desde su ficha
if "miembros" not in st.session_state:
    st.session_state["miembros"] = []


def cambiar_equipo(nombre):
    lista = st.session_state["miembros"].copy()
    if nombre in lista:
        lista.remove(nombre)
    elif len(lista) < 6:
        lista.append(nombre)
    st.session_state["miembros"] = lista


# 6. Crear las pestañas
# Usar .open para dibujar solo los gráficos y tarjetas de la pestaña visible
inicio, coleccion, ficha, comparador, equipo, por_gen, evolucion = st.tabs(
    ["Pokédex", "Colección", "Ficha", "Comparador", "Equipo",
     "Generaciones", "Evoluciones"], key="menu", on_change="rerun"
)

# Asociar cada región a su generación de introducción.
# Usar los mapas de WikiDex como complemento visual de los datos de SQLite.
# Las rutas de las imágenes se indican a partir de la carpeta común de WikiDex.
regiones = {
    "Kanto": 1,
    "Johto": 2,
    "Hoenn": 3,
    "Archi7": 3,
    "Sinnoh": 4,
    "Teselia": 5,
    "Kalos": 6,
    "Alola": 7,
    "Galar": 8,
    "Hisui": 8,
    "Paldea": 9,
    "Noroteo": 9
}
mapas = {
    "Kanto": {
        "Mapa regional": "9/99/latest/20201030141454/Mapa_de_Kanto_en_LGPE.png",
        "Pueblo Paleta": "9/9c/latest/20210706043920/Pueblo_Paleta_mapa.png",
        "Ciudad Verde": "6/68/latest/20210706043606/Ciudad_Verde_mapa.png",
        "Ciudad Plateada": "3/30/latest/20210706043301/Ciudad_Plateada_mapa.png",
        "Ciudad Celeste": "d/de/latest/20210706042925/Ciudad_Celeste_mapa.png",
        "Ciudad Carmín": "c/c0/latest/20210706042920/Ciudad_Carm%C3%ADn_mapa.png",
        "Ciudad Azulona": "e/e6/latest/20210706042622/Ciudad_Azulona_mapa.png",
        "Ciudad Fucsia": "6/67/latest/20210706043256/Ciudad_Fucsia_mapa.png",
        "Ciudad Azafrán": "f/f5/latest/20210706042250/Ciudad_Azafr%C3%A1n_mapa.png",
        "Pueblo Lavanda": "2/28/latest/20210706043914/Pueblo_Lavanda_mapa.png",
        "Isla Canela": "3/34/latest/20210706043622/Isla_Canela_mapa.png",
        "Meseta Añil": "4/46/latest/20090925230852/Meseta_A%C3%B1il_mapa.png"
    },
    "Johto": {
        "Mapa regional": "4/43/latest/20090920215330/Johto_mapa_juegos.png",
        "Pueblo Primavera": "1/12/latest/20090920214915/Pueblo_Primavera_mapa.png",
        "Ciudad Cerezo": "6/65/latest/20090917014836/Ciudad_Cerezo_mapa.png",
        "Ciudad Malva": "7/71/latest/20090917015402/Ciudad_Malva_mapa.png",
        "Ciudad Trigal": "a/a9/latest/20090917020737/Ciudad_Trigal_mapa.png",
        "Ciudad Iris": "8/81/latest/20090917011507/Ciudad_Iris_mapa.png",
        "Ciudad Orquídea": "0/0b/latest/20090917021123/Ciudad_Orqu%C3%ADdea_mapa.png",
        "Ciudad Olivo": "8/8f/latest/20090917022610/Ciudad_Olivo_mapa.png",
        "Ciudad Endrino": "5/5e/latest/20090917021701/Ciudad_Endrino_mapa.png",
        "Pueblo Azalea": "9/93/latest/20090917024054/Pueblo_Azalea_mapa.png",
        "Pueblo Caoba": "2/2d/latest/20090917023236/Pueblo_Caoba_mapa.png"
    },
    "Hoenn": {
        "Mapa regional": "1/1c/latest/20141212181244/Mapa_Hoenn_juegos.png",
        "Villa Raíz": "7/75/latest/20150913212427/Villa_Ra%C3%ADz_mapa.png",
        "Ciudad Férrica": "6/68/latest/20150913203308/Ciudad_F%C3%A9rrica_mapa.png",
        "Ciudad Portual": "e/e8/latest/20150913203146/Ciudad_Portual_mapa.png",
        "Ciudad Malvalona": "a/ac/latest/20150913203713/Ciudad_Malvalona_mapa.png",
        "Ciudad Petalia": "b/b0/latest/20150913202357/Ciudad_Petalia_mapa.png",
        "Ciudad Arborada": "e/e8/latest/20150913205146/Ciudad_Arborada_mapa.png",
        "Ciudad Calagua": "4/4a/latest/20150913210957/Ciudad_Calagua_mapa.png",
        "Ciudad Algaria": "4/41/latest/20150913211446/Ciudad_Algaria_mapa.png",
        "Arrecípolis": "6/6b/latest/20150913212258/Arrec%C3%ADpolis_mapa.png",
        "Pueblo Escaso": "0/0d/latest/20150913212704/Pueblo_Escaso_mapa.png",
        "Pueblo Azuliza": "5/52/latest/20150913212828/Pueblo_Azuliza_mapa.png",
        "Pueblo Verdegal": "3/31/latest/20150913212913/Pueblo_Verdegal_mapa.png",
        "Pueblo Pardal": "a/aa/latest/20150913213046/Pueblo_Pardal_mapa.png",
        "Pueblo Lavacalda": "0/0a/latest/20150913202931/Pueblo_Lavacalda_mapa.png",
        "Pueblo Oromar": "a/ad/latest/20150913213130/Pueblo_Oromar_mapa.png",
        "Ciudad Colosalia": "0/0f/latest/20150913213237/Ciudad_Colosalia_mapa.png"
    },
    "Archi7": {
        "Mapa regional": "3/32/latest/20081229021010/Archi7_mapa_juegos.png",
        "Isla Prima": "5/5c/latest/20081215000918/Isla_Prima_mapa.png",
        "Isla Secunda": "d/d0/latest/20081215000919/Isla_Secunda_mapa.png",
        "Isla Tera": "0/00/latest/20081215000920/Isla_Tera_mapa.png",
        "Isla Quarta": "b/be/latest/20081215000920/Isla_Quarta_mapa.png",
        "Isla Inta": "7/7a/latest/20081215000920/Isla_Inta_mapa.png",
        "Isla Exta": "b/b6/latest/20081215001106/Isla_Exta_mapa.png",
        "Isla Sétima": "5/52/latest/20081215001107/Isla_S%C3%A9tima_mapa.png"
    },
    "Sinnoh": {
        "Mapa regional": "thumb/c/c7/latest/20211208122552/Mapa_Sinnoh_DBPR.png/800px-Mapa_Sinnoh_DBPR.png",
        "Pueblo Hojaverde": "a/a4/latest/20090118102551/Pueblo_Hojaverde_mapa.png",
        "Ciudad Jubileo": "b/b5/latest/20090118102558/Ciudad_Jubileo_mapa.png",
        "Ciudad Pirita": "0/0c/latest/20090118102603/Ciudad_Pirita_mapa.png",
        "Ciudad Vetusta": "4/40/latest/20080811182144/Ciudad_Vetusta_mapa.png",
        "Ciudad Rocavelo": "0/03/latest/20090118102637/Ciudad_Rocavelo_mapa.png",
        "Ciudad Corazón": "b/b4/latest/20090118102643/Ciudad_Coraz%C3%B3n_mapa.png",
        "Ciudad Pradera": "8/8f/latest/20081226160428/Ciudad_Pradera_mapa.png",
        "Ciudad Canal": "1/1b/latest/20090118105013/Ciudad_Canal_mapa.png",
        "Ciudad Puntaneva": "0/0f/latest/20090118105003/Ciudad_Puntaneva_mapa.png",
        "Ciudad Marina": "b/b6/latest/20090118102657/Ciudad_Marina_mapa.png",
        "Pueblo Arena": "4/48/latest/20090118102813/Pueblo_Arena_mapa.png",
        "Pueblo Aromaflor": "4/4b/latest/20090118103313/Pueblo_Aromaflor_mapa.png",
        "Pueblo Sosiego": "3/31/latest/20090118110144/Pueblo_Sosiego_mapa.png",
        "Pueblo Caelestis": "b/b2/latest/20090118110135/Pueblo_Caelestis_mapa.png",
        "Zona Combate": "b/bf/latest/20090608171835/Zona_de_Combate_mapa_Sinnoh.png",
        "Zona Sobrevivir": "9/97/latest/20090531202152/Zona_Sobrevivir_mapa.png",
        "Zona Descanso": "7/7a/latest/20090608171828/Zona_Descanso_mapa.png"
    },
    "Teselia": {
        "Mapa regional": "d/dd/latest/20120710141029/Teselia2_mapa_juegos.png",
        "Pueblo Arcilla": "2/26/latest/20101216134303/Pueblo_Arcilla_mapa.png",
        "Ciudad Porcelana": "f/f2/latest/20101218120006/Ciudad_Porcelana_mapa.gif",
        "Ciudad Gres": "3/32/latest/20101225234530/Ciudad_Gres_mapa.png",
        "Ciudad Esmalte": "c/c0/latest/20101225235405/Ciudad_Esmalte_mapa.png",
        "Ciudad Mayólica": "b/bb/latest/20110215172016/Ciudad_May%C3%B3lica_mapa.png",
        "Ciudad Fayenza": "a/ac/latest/20110215172815/Ciudad_Fayenza_mapa.png",
        "Ciudad Loza": "d/d1/latest/20110215173323/Ciudad_Loza_mapa.png",
        "Ciudad Teja": "9/95/latest/20110215173744/Ciudad_Teja_mapa.png",
        "Ciudad Caolín": "c/c5/latest/20110215174314/Ciudad_Caol%C3%ADn_mapa.png",
        "Ciudad Negra": "7/73/latest/20101216035102/Ciudad_Negra-Bosque_Blanco_mapa.png",
        "Ciudad Engobe": "7/78/latest/20120712153125/Ciudad_Engobe_mapa.png",
        "Ciudad Hormigón": "f/fd/latest/20120712153823/Ciudad_Hormig%C3%B3n_mapa.png",
        "Ciudad Marga": "a/a5/latest/20121214194819/Ciudad_Marga_mapa.png",
        "Pueblo Terracota": "a/a3/latest/20110215183456/Pueblo_Terracota_mapa.png",
        "Pueblo Biscuit": "1/12/latest/20110215184219/Pueblo_Biscuit_mapa.png",
        "Pueblo Ladrillo": "1/1e/latest/20110107045016/Pueblo_Ladrillo_mapa.png",
        "Pueblo Arenisca": "f/fd/latest/20110215185550/Pueblo_Arenisca_mapa.png",
        "Pueblo Ocre": "9/9c/latest/20121214190353/Pueblo_Ocre_mapa.png",
        "Pueblo Chamota": "9/9e/latest/20121214194420/Pueblo_Chamota_mapa.png",
        "Bosque Blanco": "7/73/latest/20101216035102/Ciudad_Negra-Bosque_Blanco_mapa.png"
    },
    "Kalos": {
        "Mapa regional": "8/8d/latest/20131018190652/Mapa_Kalos_juegos.png",
        "Pueblo Boceto": "4/40/latest/20131018192950/Pueblo_Boceto_mapa.png",
        "Ciudad Novarte": "4/4f/latest/20131018191755/Ciudad_Novarte_mapa.png",
        "Ciudad Relieve": "d/d2/latest/20131018192143/Ciudad_Relieve_mapa.png",
        "Ciudad Yantra": "8/83/latest/20131019123336/Ciudad_Yantra.png",
        "Ciudad Témpera": "8/8a/latest/20131019122846/Ciudad_T%C3%A9mpera_mapa.png",
        "Ciudad Luminalia": "c/ca/latest/20131019123100/Ciudad_Luminalia_mapa.png",
        "Ciudad Romantis": "d/df/latest/20131019133326/Ciudad_Romantis_mapa.png",
        "Ciudad Fluxus": "5/54/latest/20131019134531/Ciudad_Fluxus_mapa.png",
        "Ciudad Fractal": "9/98/latest/20131019135118/Ciudad_Fractal_mapa.png",
        "Ciudad Batik": "8/8a/latest/20131225192915/Mapa_Ciudad_Batik.png",
        "Pueblo Acuarela": "b/bd/latest/20131019122049/Pueblo_Acuarela_mapa.png",
        "Pueblo Vánitas": "a/a4/latest/20131018192713/Pueblo_V%C3%A1nitas_mapa.png",
        "Pueblo Petroglifo": "5/57/latest/20131018192810/Pueblo_Petroglifo_mapa.png",
        "Pueblo Crómlech": "3/32/latest/20131018191345/Pueblo_Cr%C3%B3mlech_mapa.png",
        "Pueblo Fresco": "6/6e/latest/20131019121251/Pueblo_Fresco_mapa.jpg",
        "Pueblo Mosaico": "6/6f/latest/20131019134934/Pueblo_Mosaico_mapa.png"
    },
    "Alola": {
        "Mapa regional": "d/d6/latest/20221114184549/Mapa_Alola_USUL.png",
        "Pueblo Lilii": "e/ef/latest/20170627024917/Pueblo_Lilii_mapa.png",
        "Ciudad Hauoli": "e/ed/latest/20170627023943/Ciudad_Hauoli_mapa.png",
        "Ciudad Kantai": "f/f9/latest/20170627024421/Ciudad_Kantai_mapa.png",
        "Avenida Royale": "7/79/latest/20170627034149/Avenida_Royale_mapa.png",
        "Ciudad Konikoni": "3/34/latest/20170627024649/Ciudad_Konikoni_mapa.png",
        "Ciudad Malíe": "5/5f/latest/20170627025515/Ciudad_Mal%C3%ADe_mapa.png",
        "Pueblo Ohana": "8/89/latest/20170627025139/Pueblo_Ohana_mapa.png",
        "Aldea Tapu": "4/40/latest/20170627030156/Aldea_Tapu_mapa.png",
        "Pueblo Po": "4/42/latest/20170713033717/Pueblo_Po_%28mapa%29.png",
        "Aldea Marina": "3/36/latest/20180412072312/USUM-Mapa_Poni_Aldea_Marina.png",
        "Resort Hanohano": "1/1d/latest/20170627034511/Resort_Hanohano_mapa.png",
        "Paraíso Æther": "c/c3/latest/20170723061418/Para%C3%ADso_%C3%86ther_mapa.png"
    },
    "Galar": {
        "Mapa regional": "thumb/8/82/latest/20201109111018/Mapa_Galar_completo.png/800px-Mapa_Galar_completo.png",
        "Pueblo Yarda": "8/82/latest/20191219192413/Pueblo_Yarda_Mapa.jpg",
        "Ciudad Pistón": "6/68/latest/20191219192410/Ciudad_Pist%C3%B3n_Mapa.jpg",
        "Ciudad Artejo": "8/8a/latest/20191219192410/Ciudad_Artejo_Mapa.jpg",
        "Ciudad Puntera": "8/8c/latest/20191219192550/Ciudad_Puntera_Mapa.jpg",
        "Pueblo Par": "4/4b/latest/20191219192412/Pueblo_Par_Mapa.jpg",
        "Pueblo Hoyuelo": "e/ee/latest/20191219192411/Pueblo_Hoyuelo_Mapa.jpg",
        "Pueblo Amura": "0/09/latest/20191219192410/Pueblo_Amura_Mapa.jpg",
        "Pueblo Ladera": "3/3b/latest/20191219192412/Pueblo_Ladera_Mapa.jpg",
        "Pueblo Plié": "e/ee/latest/20191219192412/Pueblo_Pli%C3%A9_Mapa.jpg",
        "Pueblo Auriga": "e/ee/latest/20191219192411/Pueblo_Auriga_Mapa.jpg",
        "Pueblo Crampón": "9/95/latest/20191219192411/Pueblo_Cramp%C3%B3n_Mapa.jpg",
        "Villa Helada": "d/de/latest/20201024202817/Mapa_Villa_Helada.jpg"
    },
    "Hisui": {
        "Mapa regional": "d/d3/latest/20230629093303/Mapa_Hisui.png",
        "Villa Jubileo": "a/ac/latest/20230629205104/Villa_Jubileo_en_el_mapa.png",
        "Antigua Aldea Oculta": "2/25/latest/20230629205028/Antigua_Aldea_Oculta_en_el_mapa.png",
        "Poblado Diamante": "1/1b/latest/20230402074001/Pantanal_Carmes%C3%AD_Mapa_LPA.jpg",
        "Poblado Perla": "0/0b/latest/20230402074156/Tundra_Alba_Mapa_LPA.jpg"
    },
    "Paldea": {
        "Mapa regional": "thumb/0/07/latest/20221125100620/Mapa_de_Paldea.png/800px-Mapa_de_Paldea.png",
        "Pueblo Cahíz": "1/1a/latest/20221120213458/Pueblo_Cah%C3%ADz_mapa.jpg",
        "Ciudad Meseta": "6/66/latest/20221122052009/Ciudad_Meseta_mapa.png",
        "Ciudad Cántara": "d/db/latest/20221230002509/Mapa_de_Ciudad_C%C3%A1ntara_EV.jpg",
        "Ciudad Leudal": "0/0a/latest/20230114002933/Mapa_de_ciudad_leudal.jpg",
        "Pueblo Ataifor": "b/bd/latest/20221120043352/Pueblo_Altaifor_mapa.png",
        "Pueblo Pirotín": "1/1e/latest/20221122223348/Pueblo_Pirot%C3%ADn_mapa.png",
        "Pueblo Altamía": "e/e1/latest/20220924011057/Pueblo_Altam%C3%ADa_mapa_EP.png",
        "Pueblo Mestura": "0/06/latest/20230121031523/Mapa_de_pueblo_mestura.png",
        "Pueblo Marinada": "3/30/latest/20221122035612/Mapa_Pueblo_Marinada_EP.jpg",
        "Pueblo Hozkailu": "5/54/latest/20221209052612/Mapa_del_Pueblo_Hozkailu_EP.jpg",
        "Pueblo Alforno": "9/96/latest/20221230011104/Pueblo_Alforno_mapa.png",
        "Pueblo Veta": "2/24/latest/20221227020505/Mapa_de_Pueblo_Veta.png"
    },
    "Noroteo": {
        "Mapa regional": "thumb/7/76/latest/20230916081753/Mapa_de_Noroteo.png/800px-Mapa_de_Noroteo.png",
        "Villa Versui": "thumb/7/76/latest/20230916081753/Mapa_de_Noroteo.png/800px-Mapa_de_Noroteo.png"
    }
}


with inicio:
    st.markdown("""
    <div class="portada">
    <div class="bola"></div>
    <img src="https://play.pokemonshowdown.com/sprites/trainers/erika.png" alt="Erika">
    <strong>Pokédex</strong><br>De Kanto a Paldea. Consulta las fichas y forma tu equipo.
    </div>""", unsafe_allow_html=True)
    # Reservar la fila superior para los cinco indicadores
    indicadores = st.container(key="indicadores")
    izq, der = st.columns([3, 2])

    with izq:
        st.subheader("Mapa de las regiones")
        selector_gen, selector_lugar = st.columns([1, 1.3])
        opciones = {"Todas": 0}
        for numero in generaciones:
            zonas = [region for region in regiones if regiones[region] == numero]
            opciones[f"{numero}.ª · " + " y ".join(zonas)] = numero

        etiqueta = selector_gen.selectbox("Generación", list(opciones), key="gen_portada",
                                         help="Actualiza las cifras de la portada y los lugares del mapa.")
        numero_gen = opciones[etiqueta]

        # Mostrar solo los lugares de la generación elegida
        lugares = {}
        for region, numero in regiones.items():
            if numero_gen == 0 or numero_gen == numero:
                for lugar in mapas[region]:
                    lugares[f"{region} · {lugar}"] = (region, lugar)

        opcion = selector_lugar.selectbox("Región o localidad", list(lugares),
                                          key=f"lugar_portada_{numero_gen}")
        region, lugar = lugares[opcion]
        if inicio.open:
            enlace = "https://images.wikidexcdn.net/mwuploads/wikidex/" + mapas[region][lugar]
            articulo = region if lugar == "Mapa regional" else lugar
            pagina_wiki = "https://www.wikidex.net/wiki/" + articulo.replace(" ", "_")
            with st.container(key="mapa"):
                # Señalar Villa Versui en el plano general de Noroteo
                if lugar == "Villa Versui":
                    st.markdown(f'<div class="versui"><img src="{enlace}" alt="Villa Versui en Noroteo"></div>',
                                unsafe_allow_html=True)
                else:
                    st.image(enlace, width="stretch")
            st.caption(f"[{articulo} en WikiDex]({pagina_wiki}) · [Ampliar mapa]({enlace})")

    # Contar cada tipo presente en la generación, sin filtrar por localidad
    grupo = pokemon
    if numero_gen != 0:
        grupo = pokemon[pokemon["generacion"] == numero_gen]
    recuento = pd.concat([grupo["tipo_1"], grupo["tipo_2"]]).value_counts()
    maximo_tipo = int(recuento.max())
    lideres = sorted(recuento[recuento == maximo_tipo].index)
    especiales = (grupo["legendario"] == 1) | (grupo["mitico"] == 1)

    with indicadores:
        a, b, c, d, e = st.columns([1, 1.8, 0.75, 1.35, 2])
        a.metric("Pokémon", len(grupo))
        b.metric("Legendarios y míticos", int(especiales.sum()))
        c.metric("Tipos", len(recuento))
        if numero_gen == 0:
            d.metric("Generaciones", len(generaciones))
        else:
            d.metric("Generación", f"{numero_gen}.ª")
        if len(lideres) == 1:
            e.metric("Tipo más frecuente", f"{lideres[0]} · {maximo_tipo}",
                     help="Se cuentan tanto el tipo principal como el secundario.")
        else:
            e.metric("Tipos más frecuentes", " y ".join(lideres),
                     help=f"Empate con {maximo_tipo} Pokémon de cada tipo, contando ambos tipos.")
            e.caption(f"{maximo_tipo} Pokémon de cada tipo")

    with der:
        st.subheader("Pokémon del día")
        dia = pd.Timestamp.now(tz="Europe/Madrid").toordinal()
        if inicio.open:
            tarjeta(nombres[dia % len(nombres)], "cartaDia")


with coleccion:
    a, b, c = st.columns([2, 1, 2], vertical_alignment="bottom")
    orden = a.selectbox("Ordenar por", ["Número", "Nombre", "Generación"], on_change=cambiar_pagina)
    descendente = b.checkbox("Descendente", on_change=cambiar_pagina)
    columnas = {"Número": "id", "Nombre": "nombre", "Generación": ["generacion", "nombre"]}
    datos = datos.sort_values(columnas[orden], ascending=not descendente)
    if datos.empty:
        st.info("No hay resultados con esos filtros.")
    else:
        # Calcular las páginas contando también la última si tiene menos de nueve Pokémon
        paginas = (len(datos) + 8) // 9
        pagina = c.number_input(f"Página de 1 a {paginas}", 1, paginas, key="pagina")
        inicio_pagina = (pagina - 1) * 9
        # Seleccionar las nueve filas de la página actual
        seleccion = datos.iloc[inicio_pagina:inicio_pagina + 9]
        st.write(f"Mostrando {inicio_pagina + 1}–{inicio_pagina + len(seleccion)} de {len(datos)}")
        if coleccion.open:
            for i, nombre in enumerate(seleccion["nombre"]):
                # Crear una fila de tres columnas cada tres tarjetas
                if i % 3 == 0:
                    columnas = st.columns(3)
                with columnas[i % 3]:
                    tarjeta(nombre, f"carta{i}")


with ficha:
    a, b, c, d = st.columns([3, 1, 1, 1], vertical_alignment="bottom")
    elegido = a.selectbox("Pokémon", nombres, key="elegido")
    posicion = nombres.index(elegido)
    b.button("Anterior", on_click=abrir_ficha, args=(nombres[posicion - 1],))
    azar = pokemon[pokemon["nombre"] != elegido].sample(1)["nombre"].iloc[0]
    c.button("Al azar", on_click=abrir_ficha, args=(azar,))
    siguiente = nombres[(posicion + 1) % len(nombres)]
    d.button("Siguiente", on_click=abrir_ficha, args=(siguiente,))
    fila = fichas.loc[elegido]
    izq, der = st.columns([2, 3])
    with izq:
        if ficha.open:
            tarjeta(elegido, "detalle")
        miembros = st.session_state["miembros"]
        if elegido in miembros:
            st.button("Quitar del equipo", on_click=cambiar_equipo, args=(elegido,), width="stretch")
        elif len(miembros) < 6:
            st.button("Añadir al equipo", on_click=cambiar_equipo, args=(elegido,), width="stretch")
        else:
            st.info("Tu equipo ya tiene seis Pokémon.")
        st.caption(f"Equipo · {len(miembros)} de 6")
        if pd.notna(fila["evoluciona_de"]):
            anterior = pokemon.loc[pokemon["id"] == fila["evoluciona_de"], "nombre"].iloc[0]
            st.button("Evoluciona de " + anterior, on_click=abrir_ficha, args=(anterior,))
        else:
            st.caption("Sin evolución anterior")
    with der:
        if ficha.open:
            st.subheader("Estadísticas")
            valores = fila[stats].astype(int)
            valores.index = etiquetas
            # Calcular la proporción de Pokémon con un valor inferior en cada estadística
            porcentajes = (pokemon[stats] < fila[stats]).mean()
            barras(valores, porcentajes)
            st.subheader(f"{elegido} frente a los de su tipo")
            radar(fila)


with comparador:
    a, b = st.columns(2)
    uno = a.selectbox("Primer Pokémon", nombres, index=2)
    dos = b.selectbox("Segundo Pokémon", nombres, index=5)
    if comparador.open:
        izq, centro, der = st.columns([1, 2, 1])
        with izq:
            tarjeta(uno, "cartaA")
        with der:
            tarjeta(dos, "cartaB")
        with centro:
            tabla = fichas.loc[[uno, dos], stats].T
            tabla.index = etiquetas
            fig, ax = plt.subplots(figsize=(7, 5))
            ax.set_facecolor("#0A2222")
            fig.set_facecolor("#0A2222")
            tabla.plot.barh(ax=ax, color=[menta, dorado], width=0.8)
            for grupo in ax.containers:
                ax.bar_label(grupo, padding=4, fontsize=13)
            ax.set_xlim(0, tabla.max().max() * 1.2)
            ax.set_xticks([])
            ax.spines[:].set_visible(False)
            ax.tick_params(labelsize=13)
            ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False, ncol=2, fontsize=13)
            ax.invert_yaxis()
            st.pyplot(fig)
            plt.close(fig)
            diferencia = abs(fichas.loc[uno, "total"] - fichas.loc[dos, "total"])
            st.write(f"Diferencia de {diferencia} puntos")


# 7. Comparar generaciones y evoluciones
with por_gen:
    a, b = st.columns(2)
    grupos = a.multiselect("Generaciones", generaciones, default=[1, 9])
    opciones = dict(zip(etiquetas, stats))
    opciones.update({"Total": "total", "Altura (m)": "altura_m", "Peso (kg)": "peso_kg",
                     "Ratio de captura": "ratio_captura"})
    variable = b.selectbox("Dato que quieres comparar", list(opciones), index=6)
    base = pokemon[pokemon["generacion"].isin(grupos)]
    if st.checkbox("Excluir legendarios y míticos"):
        base = base[(base["legendario"] == 0) & (base["mitico"] == 0)]
    if len(grupos) < 2:
        st.info("Selecciona al menos dos generaciones.")
    elif por_gen.open:
        resumen = base.groupby("generacion")[opciones[variable]].agg(["size", "mean", "min", "max"])
        resumen.columns = ["Cantidad", "Media", "Mínimo", "Máximo"]
        st.subheader(f"{variable} · La generación {resumen['Media'].idxmax()} tiene la media más alta")
        resumen.index.name = "Generación"
        resumen.index = resumen.index.astype(str)
        st.bar_chart(resumen["Media"], color=menta, x_label="Generación", y_label="Media")
        distancia = resumen["Media"].max() - resumen["Media"].min()
        st.write(f"Diferencia entre la mayor y la menor media · {distancia:.2f}")
        st.dataframe(resumen.round(2))


with evolucion:
    a, b = st.columns(2)
    grupos = a.multiselect("Generaciones de origen", generaciones, placeholder="Todas")
    sentido = b.selectbox(
        "Variación de las estadísticas al evolucionar",
        ["Todas las evoluciones", "Gana puntos", "Mantiene los mismos puntos", "Pierde puntos"],
        help="Se compara la suma de las seis estadísticas base antes y después de evolucionar."
    )
    ev = evoluciones[evoluciones["generacion"].isin(grupos or generaciones)]
    if sentido == "Gana puntos":
        ev = ev[ev["cambio"] > 0]
    elif sentido == "Mantiene los mismos puntos":
        ev = ev[ev["cambio"] == 0]
    elif sentido == "Pierde puntos":
        ev = ev[ev["cambio"] < 0]

    if ev.empty:
        st.info("No hay evoluciones con estos filtros. Prueba otra generación o elige todas las evoluciones.")
    else:
        # Contar cada evolución una vez, aunque el mismo Pokémon tenga varias opciones
        if sentido == "Todas las evoluciones" and evolucion.open:
            suben = (ev["cambio"] > 0).sum()
            iguales = (ev["cambio"] == 0).sum()
            bajan = (ev["cambio"] < 0).sum()
            titulo = f"En {suben} de {len(ev)} evoluciones aumenta la suma de las seis estadísticas base"
            distribucion = st.expander(titulo, on_change="rerun")
            if distribucion.open:
                with distribucion:
                    recuento = pd.Series([suben, iguales, bajan],
                                         index=["Gana puntos", "Mantiene los puntos", "Pierde puntos"])
                    barras(recuento)
        elif evolucion.open:
            st.caption("El filtro compara la suma de las seis estadísticas base antes y después de evolucionar.")

        # Ordenar los Pokémon de origen por nombre o por su número real en la Pokédex
        a, b, c = st.columns([1.1, 1.5, 1.5])
        modo = a.selectbox("Buscar por", ["Nombre", "Número de Pokédex"])
        origenes = ev.drop_duplicates("numero")
        if modo == "Número de Pokédex":
            origenes = origenes.sort_values("numero")

        def mostrar_origen(nombre):
            if modo == "Número de Pokédex":
                return f"#{fichas.loc[nombre, 'id']:04d} · {nombre}"
            return nombre

        # Conservar la selección al cambiar de modo si sigue cumpliendo los filtros
        opciones_origen = origenes["anterior"].tolist()
        clave = "origen_" + modo
        if st.session_state.get(clave) not in opciones_origen:
            previo = st.session_state.get("ultimo_origen")
            st.session_state[clave] = previo if previo in opciones_origen else opciones_origen[0]
        antes = b.selectbox("Pokémon de origen", opciones_origen, key=clave,
                            format_func=mostrar_origen, filter_mode="contains")
        st.session_state["ultimo_origen"] = antes
        destinos = ev.loc[ev["anterior"] == antes, "evolucion"].tolist()
        despues = c.selectbox("Evoluciona a", destinos)
        if evolucion.open:
            cambio = fichas.loc[despues, "total"] - fichas.loc[antes, "total"]
            if cambio > 0:
                resultado = f"Gana {cambio} puntos"
            elif cambio < 0:
                resultado = f"Pierde {abs(cambio)} puntos"
            else:
                resultado = f"Mantiene sus {fichas.loc[antes, 'total']} puntos"
            st.subheader(f"{antes} → {despues} · {resultado}")
            izq, centro, der = st.columns([1, 2, 1])
            with izq:
                tarjeta(antes, "cartaAntes")
            with der:
                tarjeta(despues, "cartaDespues")
            with centro:
                ganancias = fichas.loc[despues, stats] - fichas.loc[antes, stats]
                ganancias.index = etiquetas
                st.bar_chart(ganancias.astype(int), horizontal=True, sort=False, color=menta)
            st.write("**Variación de puntos al evolucionar por generación de origen**")
            resumen = ev.groupby("generacion")["cambio"].agg(["size", "mean", "min", "max"])
            resumen.index.name = "Generación"
            resumen.columns = ["Evoluciones", "Media (puntos)", "Mínimo (puntos)", "Máximo (puntos)"]
            st.dataframe(resumen.round(2))


# 8. Consultar las debilidades del equipo
# Indicar los tipos que reciben daño doble, reducido o nulo de cada ataque
eficacia = {
    "Normal": ("", "Roca Acero", "Fantasma"),
    "Lucha": ("Normal Roca Acero Hielo Siniestro", "Volador Veneno Bicho Psíquico Hada", "Fantasma"),
    "Volador": ("Lucha Bicho Planta", "Roca Acero Eléctrico", ""),
    "Veneno": ("Planta Hada", "Veneno Tierra Roca Fantasma", "Acero"),
    "Tierra": ("Veneno Roca Acero Fuego Eléctrico", "Bicho Planta", "Volador"),
    "Roca": ("Volador Bicho Fuego Hielo", "Lucha Tierra Acero", ""),
    "Bicho": ("Planta Psíquico Siniestro", "Lucha Volador Veneno Fantasma Acero Fuego Hada", ""),
    "Fantasma": ("Fantasma Psíquico", "Siniestro", "Normal"),
    "Acero": ("Roca Hielo Hada", "Acero Fuego Agua Eléctrico", ""),
    "Fuego": ("Bicho Acero Planta Hielo", "Roca Fuego Agua Dragón", ""),
    "Agua": ("Tierra Roca Fuego", "Agua Planta Dragón", ""),
    "Planta": ("Tierra Roca Agua", "Volador Veneno Bicho Acero Fuego Planta Dragón", ""),
    "Eléctrico": ("Volador Agua", "Planta Eléctrico Dragón", "Tierra"),
    "Psíquico": ("Lucha Veneno", "Acero Psíquico", "Siniestro"),
    "Hielo": ("Volador Tierra Planta Dragón", "Acero Fuego Agua Hielo", ""),
    "Dragón": ("Dragón", "Acero", "Hada"),
    "Siniestro": ("Fantasma Psíquico", "Lucha Siniestro Hada", ""),
    "Hada": ("Lucha Dragón Siniestro", "Veneno Acero Fuego", "")
}


def dano(ataque, fila):
    doble, mitad, nulo = eficacia[ataque]
    # Multiplicar los factores de ambos tipos y comprobar si hay inmunidad
    valor = 1.0
    for tipo in [fila["tipo_1"], fila["tipo_2"]]:
        if pd.isna(tipo):
            continue
        if tipo in nulo.split():
            return 0.0
        if tipo in doble.split():
            valor *= 2
        if tipo in mitad.split():
            valor *= 0.5
    return valor


def color_dano(valor):
    if valor > 1:
        return "background-color: #814941"
    if valor < 1:
        return "background-color: #365E51"
    return ""


with equipo:
    seleccion = st.multiselect("Tu equipo", nombres, max_selections=6, key="miembros")
    if not seleccion:
        st.info("Elige hasta seis Pokémon aquí o desde sus fichas.")
    elif equipo.open:
        tabla = pd.DataFrame(index=list(eficacia))
        for i, nombre in enumerate(seleccion):
            if i % 3 == 0:
                columnas = st.columns(3)
            with columnas[i % 3]:
                tarjeta(nombre, f"cartaEquipo{i}")
            tabla[nombre] = [dano(ataque, fichas.loc[nombre]) for ataque in eficacia]
        debiles = (tabla > 1).sum(axis=1)
        st.subheader("Debilidades compartidas")
        if debiles.max() < 2:
            st.write("No hay debilidades compartidas.")
        for ataque in debiles[debiles >= 2].index:
            afectados = tabla.columns[tabla.loc[ataque] > 1]
            st.write(f"**{ataque}** · " + ", ".join(afectados))
        st.caption("Daño recibido según los tipos. 0 indica inmunidad, 1 daño normal y 2 o 4 debilidad.")
        tabla.index.name = "Ataque"
        st.dataframe(tabla.style.map(color_dano).format("{:g}"))
