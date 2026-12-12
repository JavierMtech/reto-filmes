# Dashboard de filmes

Dashboard interactivo en Streamlit para consultar y registrar filmes, con un libro de visitas.

## Funcionalidades
- Consulta de todos los filmes.
- Búsqueda por título (coincidencia parcial, sin distinguir mayúsculas).
- Filtro por director con total de resultados.
- Alta de nuevos filmes.
- Registro y consulta de comentarios de visitantes.

## Tecnologías
- Python y Streamlit
- Firestore: colección `movies` (`name`, `genre`, `director`, `company`)
- PostgreSQL en Aiven: base `guests`, tabla `people` (`email`, `comment`)

## Estructura
- `app.py`: aplicación principal.
- `configurar.py`: carga inicial de la base de datos, la tabla y los filmes de ejemplo.
- `requirements.txt`: dependencias.

## Ejecución local
Se requiere la llave de Firebase como `firebase-key.json` y el Service URI de PostgreSQL.

    pip install -r requirements.txt
    python configurar.py
    python -m streamlit run app.py

Las credenciales no se incluyen en el repositorio.
