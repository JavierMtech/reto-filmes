# Dashboard de filmes
Streamlit + Firestore (colección `movies`) + PostgreSQL (base `guests`, tabla `people`).

## Guía paso a paso

### 1. Instala
Python, Git y Visual Studio Code. Abre esta carpeta en VS Code.

### 2. Cuentas
- GitHub: https://github.com (créala primero)
- Firebase: https://console.firebase.google.com (entra con Google)
- Aiven: https://aiven.io
- Streamlit: https://share.streamlit.io (entra con GitHub)

### 3. Firebase
1. Crear proyecto.
2. Firestore Database > Crear base de datos > modo producción.
3. Engrane > Configuración del proyecto > Cuentas de servicio > Generar nueva clave privada.
4. Guarda el archivo en esta carpeta con el nombre `firebase-key.json`.

### 4. Aiven
Create service > PostgreSQL > plan Free. Cuando diga Running, copia el **Service URI**.

### 5. Corre (en la terminal de VS Code)
    pip install -r requirements.txt
    python configurar.py
    python -m streamlit run app.py

### 6. Sube a GitHub
En VS Code: icono de Source Control > **Publish to GitHub** > repositorio **público**.
No arrastres los archivos en la página de GitHub: podrías subir tus contraseñas.

### 7. Publica
En share.streamlit.io: Create app > elige tu repositorio > archivo `app.py`.
En **Advanced settings > Secrets** pega todo el contenido de `.streamlit/secrets.toml`. Deploy.

### Entregable
URL del repositorio y URL de la app.
