"""Se corre una sola vez: crea base guests, tabla people, secretos y 20 filmes."""
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import firebase_admin
import psycopg2
from firebase_admin import credentials, firestore

llave = json.loads(Path("firebase-key.json").read_text(encoding="utf-8"))
uri = input("Pega el Service URI de Aiven y presiona Enter: ").strip()

# 1. Base de datos guests y tabla people
conexion = psycopg2.connect(uri)
conexion.autocommit = True
with conexion.cursor() as cursor:
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'guests'")
    if not cursor.fetchone():
        cursor.execute("CREATE DATABASE guests")
conexion.close()

uri_guests = urlunsplit(urlsplit(uri)._replace(path="/guests"))
conexion = psycopg2.connect(uri_guests)
with conexion, conexion.cursor() as cursor:
    cursor.execute("CREATE TABLE IF NOT EXISTS people (email TEXT, comment TEXT)")
conexion.close()

# 2. Archivo de secretos
lineas = ["[firebase]"] + [f"{k} = {json.dumps(v)}" for k, v in llave.items()]
lineas += ["", "[postgres]", f"url = {json.dumps(uri_guests)}"]
Path(".streamlit").mkdir(exist_ok=True)
Path(".streamlit/secrets.toml").write_text("\n".join(lineas), encoding="utf-8")

# 3. Filmes de ejemplo (solo si la colección está vacía)
FILMES = [
    ("Inception", "Sci-Fi", "Christopher Nolan", "Warner Bros"),
    ("Interstellar", "Sci-Fi", "Christopher Nolan", "Paramount"),
    ("The Dark Knight", "Action", "Christopher Nolan", "Warner Bros"),
    ("Pulp Fiction", "Crime", "Quentin Tarantino", "Miramax"),
    ("Django Unchained", "Western", "Quentin Tarantino", "Columbia"),
    ("Jurassic Park", "Adventure", "Steven Spielberg", "Universal"),
    ("Jaws", "Thriller", "Steven Spielberg", "Universal"),
    ("E.T. the Extra-Terrestrial", "Sci-Fi", "Steven Spielberg", "Universal"),
    ("Roma", "Drama", "Alfonso Cuarón", "Netflix"),
    ("Gravity", "Sci-Fi", "Alfonso Cuarón", "Warner Bros"),
    ("Pan's Labyrinth", "Fantasy", "Guillermo del Toro", "Warner Bros"),
    ("The Shape of Water", "Fantasy", "Guillermo del Toro", "Fox Searchlight"),
    ("Pinocchio", "Animation", "Guillermo del Toro", "Netflix"),
    ("The Irishman", "Crime", "Martin Scorsese", "Netflix"),
    ("Goodfellas", "Crime", "Martin Scorsese", "Warner Bros"),
    ("Lady Bird", "Drama", "Greta Gerwig", "A24"),
    ("Barbie", "Comedy", "Greta Gerwig", "Warner Bros"),
    ("Parasite", "Thriller", "Bong Joon-ho", "CJ Entertainment"),
    ("Okja", "Adventure", "Bong Joon-ho", "Netflix"),
    ("Marriage Story", "Drama", "Noah Baumbach", "Netflix"),
]
firebase_admin.initialize_app(credentials.Certificate(llave))
coleccion = firestore.client().collection("movies")
if not list(coleccion.limit(1).stream()):
    for filme in FILMES:
        coleccion.add(dict(zip(["name", "genre", "director", "company"], filme)))
print("¡Listo! Ahora corre: python -m streamlit run app.py")
