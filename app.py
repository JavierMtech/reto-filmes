"""Dashboard de filmes con Streamlit, Firestore y PostgreSQL."""
import firebase_admin
import pandas as pd
import psycopg2
import streamlit as st
from firebase_admin import credentials, firestore

COLUMNAS = ["name", "genre", "director", "company"]


# ---------- Conexiones ----------
@st.cache_resource
def conectar_firestore():
    """Abre la conexión a Firestore una sola vez."""
    if not firebase_admin._apps:
        cred = credentials.Certificate(dict(st.secrets["firebase"]))
        firebase_admin.initialize_app(cred)
    return firestore.client()


def ejecutar_sql(consulta, parametros=None, leer=False):
    """Ejecuta una consulta en PostgreSQL y cierra la conexión."""
    conexion = psycopg2.connect(st.secrets["postgres"]["url"])
    try:
        with conexion, conexion.cursor() as cursor:
            cursor.execute(consulta, parametros)
            if leer:
                columnas = [c[0] for c in cursor.description]
                return pd.DataFrame(cursor.fetchall(), columns=columnas)
    finally:
        conexion.close()


# ---------- Filmes (Firestore) ----------
@st.cache_data
def cargar_filmes():
    """Lee toda la colección movies en un dataframe."""
    documentos = conectar_firestore().collection("movies").stream()
    return pd.DataFrame([d.to_dict() for d in documentos], columns=COLUMNAS)


def buscar_por_titulo(df, texto):
    """Coincidencia 'que contenga', sin distinguir mayúsculas."""
    return df[df["name"].str.contains(texto, case=False, na=False, regex=False)]


def filtrar_por_director(df, director):
    """Filmes realizados por un director."""
    return df[df["director"] == director]


def insertar_filme(filme):
    """Agrega un documento a la colección movies."""
    conectar_firestore().collection("movies").add(filme)
    cargar_filmes.clear()  # para que el filme nuevo aparezca


# ---------- Interfaz ----------
st.title("Netflix: dashboard de filmes")
filmes = cargar_filmes()

if st.sidebar.checkbox("Mostrar todos los filmes"):
    st.header("Todos los filmes")
    st.dataframe(filmes)

st.sidebar.divider()
titulo = st.sidebar.text_input("Título del filme")
if st.sidebar.button("Buscar filmes"):
    resultado = buscar_por_titulo(filmes, titulo.strip())
    st.header("Resultado de la búsqueda")
    st.write(f"Total de filmes encontrados: {len(resultado)}")
    st.dataframe(resultado)

st.sidebar.divider()
director = st.sidebar.selectbox("Seleccionar director",
                                sorted(filmes["director"].dropna().unique()))
if st.sidebar.button("Filtrar director"):
    resultado = filtrar_por_director(filmes, director)
    st.header(f"Filmes de {director}")
    st.write(f"Total de filmes encontrados: {len(resultado)}")
    st.dataframe(resultado)

st.sidebar.divider()
st.sidebar.subheader("Nuevo filme")
with st.sidebar.form("nuevo_filme", clear_on_submit=True):
    nuevo = {
        "name": st.text_input("Nombre"),
        "genre": st.text_input("Género"),
        "director": st.text_input("Director"),
        "company": st.text_input("Compañía"),
    }
    if st.form_submit_button("Crear filme"):
        nuevo = {campo: valor.strip() for campo, valor in nuevo.items()}
        if all(nuevo.values()):
            insertar_filme(nuevo)
            st.session_state["aviso"] = "Filme registrado"
            st.rerun()
        else:
            st.error("Llena todos los campos")
if "aviso" in st.session_state:
    st.sidebar.success(st.session_state.pop("aviso"))

# ---------- Libro de visitas (PostgreSQL) ----------
st.sidebar.divider()
st.sidebar.subheader("Libro de visitas")
with st.sidebar.form("visitas", clear_on_submit=True):
    email = st.text_input("Email")
    comentario = st.text_area("Comentario")
    if st.form_submit_button("Registrar comentario"):
        if "@" in email and comentario.strip():
            ejecutar_sql("INSERT INTO people (email, comment) VALUES (%s, %s)",
                         (email.strip(), comentario.strip()))
            st.success("¡Gracias por tu visita!")
        else:
            st.error("Escribe un email válido y un comentario")

if st.sidebar.button("Ver comentarios"):
    st.header("Comentarios de visitantes")
    st.dataframe(ejecutar_sql("SELECT email, comment FROM people", leer=True))
