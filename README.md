# Práctica de Agno n.º 2
## Profesor de Idiomas: interfaz propia sobre la API de AgentOS

Aplicación educativa que implementa un agente de inteligencia artificial para practicar idiomas. Utiliza **Agno AgentOS** como backend, **Google Gemini** como modelo de lenguaje, **PostgreSQL con PgVector** para la base de conocimiento y **Streamlit** para construir una interfaz web propia.

El estudiante puede registrarse, iniciar sesión, conversar con el profesor, administrar conversaciones, cargar documentos y comprobar los fragmentos recuperados por la base vectorial.

---

## Tabla de contenido

- [Objetivo](#objetivo)
- [Funcionalidades](#funcionalidades)
- [Arquitectura y tecnologías](#arquitectura-y-tecnologías)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Requisitos](#requisitos)
- [Instalación y configuración](#instalación-y-configuración)
- [Ejecución](#ejecución)
- [Uso de la aplicación](#uso-de-la-aplicación)
- [API y autenticación](#api-y-autenticación)
- [Base de conocimiento](#base-de-conocimiento)
- [Herramientas del agente](#herramientas-del-agente)
- [Generar el informe PDF](#generar-el-informe-pdf)
- [Solución de problemas](#solución-de-problemas)
- [Seguridad](#seguridad)

---

## Objetivo

Construir un agente profesor de idiomas con Agno que explique reglas gramaticales, corrija errores y proponga ejercicios. Además, desarrollar una interfaz propia que consuma la API REST de AgentOS y permita gestionar conversaciones y documentos de conocimiento.

## Funcionalidades

### Agente profesor de idiomas

- Pregunta qué idioma desea aprender el estudiante y cuál es su nivel (A1–C2).
- Explica en el idioma del estudiante y propone práctica en el idioma objetivo.
- Corrige errores con amabilidad, muestra la forma correcta y explica la regla.
- Consulta primero la base de conocimiento y, si hace falta, utiliza la búsqueda web.
- Finaliza las explicaciones con un mini ejercicio.

### Interfaz web en Streamlit

La aplicación contiene tres secciones:

- **Chat:** enviar mensajes, ver las respuestas y consultar las herramientas utilizadas.
- **Documentos:** cargar archivos PDF, TXT y Markdown, revisar su estado y eliminarlos.
- **Probar recuperación:** buscar directamente en la base vectorial y examinar los fragmentos encontrados.

### Usuarios y conversaciones

- Registro e inicio/cierre de sesión.
- Contraseñas protegidas con PBKDF2-HMAC-SHA256 y salt individual.
- Tokens JWT con duración de ocho horas.
- Crear, consultar, renombrar y eliminar conversaciones.
- Consultar el historial de mensajes de cada sesión.

### Conocimiento documental

- Cargar documentos desde la interfaz.
- Procesar y fragmentar su contenido (chunking).
- Generar embeddings con Gemini.
- Guardar los vectores en PostgreSQL con PgVector.
- Realizar búsquedas híbridas y revisar los pasajes recuperados.

---

## Arquitectura y tecnologías

| Componente | Tecnología | Función |
|---|---|---|
| Interfaz | Streamlit | Chat, documentos, recuperación y acceso |
| Cliente HTTP | Requests | Comunicación con la API |
| Backend | Agno AgentOS y FastAPI | Ejecución del agente y API REST |
| Modelo de lenguaje | Google Gemini | Generación de respuestas |
| Embeddings | Gemini Embedder | Representación vectorial de fragmentos |
| Base de datos | PostgreSQL | Persistencia de información |
| Extensión vectorial | PgVector | Almacenamiento y búsqueda de vectores |
| Contenedores | Docker Compose | Ejecución local de PostgreSQL |
| Autenticación | JWT y PyJWT | Protección de rutas |
| Herramientas | WebSearchTools y herramienta propia | Búsqueda y lectura web |

### Direcciones locales

| Servicio | Dirección |
|---|---|
| Interfaz Streamlit | http://localhost:8501 |
| API AgentOS | http://localhost:7777 |
| Documentación Swagger | http://localhost:7777/docs |
| PostgreSQL (puerto del equipo) | localhost:5533 |

El contenedor utiliza internamente el puerto PostgreSQL 5432 y Docker lo publica en el puerto 5533 del equipo.

## Estructura del proyecto

```text
Pr-ctica-de-Agno-n.-2-/
├── backend/
│   ├── agentos.py             # Configuración del agente y servidor AgentOS
│   └── auth.py                # Registro, login y generación de JWT
├── docs/
│   └── ingles.pdf             # Documento de ejemplo
├── frontend/
│   ├── app.py                 # Interfaz web Streamlit
│   └── api.py                 # Cliente de la API REST
├── informe/
│   ├── capturas/              # Evidencias para el informe
│   └── generar_informe.py     # Generador del informe PDF
├── .env.example               # Plantilla de configuración
├── .gitignore                 # Archivos excluidos de Git
├── docker-compose.yml         # PostgreSQL con PgVector
├── requirements.txt           # Dependencias Python
└── README.md                  # Documentación
```

Los archivos `.env`, `backend/credentials.json` y `backend/token.json` son locales y privados; no deben subirse al repositorio. El entorno virtual tampoco se publica.

## Requisitos

- Windows 10/11.
- Python 3.10 o superior.
- Docker Desktop instalado y en ejecución.
- Git (para clonar el repositorio).
- Visual Studio Code u otro editor (recomendado).
- Una clave de API de Google Gemini.

---

## Instalación y configuración

Los comandos siguientes se ejecutan desde **PowerShell**.

### 1. Clonar el repositorio

```powershell
git clone https://github.com/Jaimeq2007/Pr-ctica-de-Agno-n.-2-.git
cd Pr-ctica-de-Agno-n.-2-
```

Si ya tienes el proyecto en tu computadora, abre la terminal en su carpeta raíz y continúa.

### 2. Crear y activar el entorno virtual

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Crear el archivo .env

Copia la plantilla:

```powershell
Copy-Item .env.example .env
```

Genera un secreto aleatorio para JWT:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Abre el archivo:

```powershell
notepad .env
```

Completa los valores:

```env
GOOGLE_API_KEY=TU_CLAVE_DE_GEMINI
JWT_SECRET=TU_SECRETO_ALEATORIO_DE_AL_MENOS_32_CARACTERES
```

- `GOOGLE_API_KEY`: clave utilizada por los servicios de Gemini.
- `JWT_SECRET`: secreto utilizado para firmar y verificar tokens JWT; debe tener al menos 32 caracteres.

No compartas ni publiques el archivo `.env` ni los valores que contiene.

### 5. Iniciar PostgreSQL con PgVector

Asegúrate de que Docker Desktop esté iniciado. Desde la raíz del proyecto ejecuta:

```powershell
docker compose up -d
```

Comprueba el contenedor:

```powershell
docker ps
```

El archivo `docker-compose.yml` crea el servicio `pgvector_p2` a partir de `pgvector/pgvector:pg16`. Publica PostgreSQL en `127.0.0.1:5533` y utiliza el volumen `pgdata_p2` para conservar los datos entre reinicios.

### 6. Conexión a la base de datos

Si no se define `DB_URL` en `.env`, el backend utiliza esta conexión predeterminada:

```text
postgresql+psycopg://ai:ai@localhost:5533/ai
```

Si modificas la configuración de PostgreSQL, asegúrate de que el usuario, contraseña, puerto y base de datos coincidan.

---

## Ejecución

Deben permanecer activos tres componentes: PostgreSQL, el backend AgentOS y la interfaz Streamlit.

### 1. Iniciar el backend

Abre una primera terminal PowerShell en la raíz del proyecto:

```powershell
.venv\Scripts\Activate.ps1
cd backend
python agentos.py
```

El backend inicia AgentOS en el puerto 7777. Puedes comprobar la API en:

- API: http://localhost:7777
- Documentación interactiva: http://localhost:7777/docs

Deja esta terminal abierta.

### 2. Iniciar la interfaz

Abre una **segunda terminal** en la raíz del proyecto:

```powershell
.venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Abre en el navegador:

http://localhost:8501

Deja también esta terminal abierta mientras utilizas la aplicación.

### Orden de inicio recomendado

1. Abrir Docker Desktop.
2. Ejecutar `docker compose up -d`.
3. Iniciar el backend con `python agentos.py` desde `backend/`.
4. Iniciar Streamlit con `streamlit run frontend/app.py` desde la raíz.
5. Entrar a http://localhost:8501.

---

## Uso de la aplicación

### 1. Registro e inicio de sesión

1. Abre http://localhost:8501.
2. En **Registrarse**, introduce un usuario de 3 a 30 caracteres (letras, números, punto, guion o guion bajo).
3. Introduce una contraseña de al menos 8 caracteres.
4. Pulsa **Crear cuenta**.
5. Para próximas visitas, utiliza la pestaña **Iniciar sesión**.

### 2. Chat con el profesor

1. Inicia sesión.
2. En la barra lateral, pulsa **Nueva conversación**.
3. Escribe una pregunta o selecciona una sugerencia.
4. Revisa la respuesta del agente.
5. Si se utilizaron herramientas, la interfaz muestra sus nombres y permite abrir el detalle.

Ejemplos de consultas:

```text
Quiero aprender inglés. Estoy en nivel A2. ¿Por dónde empezamos?
Explícame la diferencia entre present perfect y past simple.
Corrige esta oración y explícame el error: She go to school every day.
```

### 3. Administrar conversaciones

Desde la barra lateral puedes crear conversaciones, abrir sesiones anteriores, renombrarlas, eliminarlas y cerrar la sesión. El historial se consulta a través de AgentOS.

### 4. Cargar documentos

1. Abre la pestaña **Documentos**.
2. Selecciona un archivo PDF, TXT o Markdown.
3. Selecciona la estrategia de fragmentación disponible.
4. Ajusta el tamaño del fragmento y el solapamiento si lo necesitas.
5. Pulsa **Cargar en la base vectorial**.
6. Espera a que termine el procesamiento y comprueba el estado.

El archivo `docs/ingles.pdf` es un documento de ejemplo. **No se indexa automáticamente al iniciar el sistema**: debe cargarse desde la pestaña Documentos.

### 5. Probar la recuperación

1. Abre **Probar recuperación**.
2. Escribe una consulta relacionada con el documento cargado.
3. Pulsa **Buscar**.
4. Revisa los fragmentos y metadatos devueltos.

Consulta de ejemplo:

```text
How do I say my age in English?
```

Esta función permite evaluar la búsqueda documental independientemente de la respuesta conversacional del agente.

---

## API y autenticación

El backend incorpora un router de autenticación propio y el middleware JWT de AgentOS.

### Rutas de autenticación

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/register` | Registra un usuario |
| POST | `/auth/login` | Inicia sesión y devuelve un token |

Las rutas de registro e inicio de sesión están excluidas de la exigencia de token para permitir la autenticación. Las demás rutas protegidas requieren el encabezado:

```http
Authorization: Bearer <token>
```

El token expira después de ocho horas. El middleware está configurado con `user_isolation=True` para aislar los datos por usuario.

### Operaciones de AgentOS utilizadas

La interfaz consume endpoints de AgentOS para:

- Consultar, crear, renombrar y eliminar sesiones.
- Consultar el historial de ejecuciones.
- Enviar mensajes al agente `profesor-idiomas`.
- Consultar la configuración de conocimiento.
- Cargar, listar, consultar el estado y eliminar documentos.
- Buscar contenido en la base de conocimiento.

La lista completa de endpoints se encuentra en http://localhost:7777/docs.

---

## Base de conocimiento

La base de conocimiento se configura en `backend/agentos.py` con los siguientes parámetros:

| Parámetro | Configuración |
|---|---|
| Nombre | Material de idiomas |
| Tabla vectorial | `idiomas_p2` |
| Motor | PostgreSQL + PgVector |
| Tipo de búsqueda | `SearchType.hybrid` |
| Embeddings | `GeminiEmbedder` |
| Modelo de embeddings | `gemini-embedding-001` |
| Dimensiones | 1536 |
| Máximo de resultados | 5 |

### Flujo de procesamiento documental

1. El usuario carga un documento desde Streamlit.
2. La API de AgentOS recibe el archivo.
3. Se procesa el contenido mediante el lector correspondiente.
4. El texto se divide en fragmentos según el tamaño y solapamiento elegidos.
5. Gemini genera los embeddings.
6. PgVector almacena los vectores y el contenido asociado.
7. Cuando se consulta, la búsqueda híbrida recupera los fragmentos relevantes.
8. El agente utiliza el conocimiento recuperado para elaborar la respuesta.

La pestaña **Probar recuperación** permite consultar la base vectorial sin necesidad de iniciar una conversación con el agente.

---

## Herramientas del agente

### Búsqueda web — WebSearchTools

Permite al agente buscar información en Internet para complementar el material documental.

### Lectura de páginas — `leer_pagina_web`

Herramienta personalizada en `backend/agentos.py`. Recibe una URL, realiza una solicitud HTTP, extrae texto con BeautifulSoup y devuelve hasta 6000 caracteres.

### Integración opcional con Gmail

El backend contempla `GmailTools`, que se activa cuando existe el archivo local `backend/credentials.json`. La integración está configurada con permisos de solo lectura para consultar correos recientes, no leídos y realizar búsquedas.

Gmail es opcional y no se necesita para las funciones principales del profesor de idiomas. Sus credenciales y el archivo `backend/token.json` deben mantenerse privados.

---

## Generar el informe PDF

El proyecto incluye `informe/generar_informe.py`, que genera un documento PDF con ReportLab.

1. Guarda las evidencias en `informe/capturas/`.
2. Utiliza los nombres esperados por el script, como `01_docker.png`, `02_backend.png`, `03_docs.png`, `04_registro.png` y los demás nombres indicados en las llamadas a `captura()`.
3. Abre `informe/generar_informe.py` y reemplaza `REPOSITORIO` por la URL de este repositorio.
4. Desde la raíz del proyecto, con el entorno virtual activo, ejecuta:

```powershell
python informe/generar_informe.py
```

El informe se genera en:

```text
informe/Informe_Practica2.pdf
```

Si falta una captura, el script incluye un espacio indicando la evidencia pendiente.

---

## Solución de problemas

### Docker no inicia o no aparece el contenedor

- Comprueba que Docker Desktop esté abierto.
- Ejecuta `docker ps -a` para revisar los contenedores.
- Vuelve a ejecutar `docker compose up -d` desde la raíz.
- Comprueba que el puerto 5533 no esté ocupado.

### Error de conexión con PostgreSQL

- Verifica que `pgvector_p2` esté activo.
- Comprueba `DB_URL`, si la configuraste.
- Revisa que las credenciales, el puerto y la base de datos coincidan con Docker Compose.

### Error de Gemini

- Comprueba que `GOOGLE_API_KEY` esté definida en `.env`.
- Verifica que la clave sea válida.
- Reinicia el backend después de cambiar la configuración.

### Error de JWT

- Verifica que `JWT_SECRET` esté definido.
- Asegúrate de que tenga al menos 32 caracteres.
- Reinicia AgentOS después de modificarlo.

### La interfaz no se conecta al backend

- Comprueba que AgentOS esté activo en el puerto 7777.
- Abre http://localhost:7777/docs.
- Si definiste `AGENTOS_URL`, verifica que apunte a la dirección correcta.

### La búsqueda no devuelve resultados

- Comprueba que cargaste un documento desde **Documentos**.
- Espera a que el estado sea `completed`.
- Prueba una consulta relacionada con el contenido del archivo.
- Verifica que PostgreSQL y PgVector estén activos.

---

## Seguridad

Este proyecto está diseñado para ejecución local y fines educativos.

- No publiques `.env`, claves de API, secretos JWT ni credenciales.
- No subas `backend/credentials.json` ni `backend/token.json`.
- No compartas contraseñas ni tokens de sesión.
- Mantén actualizado `.gitignore`.
- La herramienta `leer_pagina_web` solicita la URL que recibe. Antes de exponer el servicio públicamente se deben añadir validaciones para impedir solicitudes a direcciones internas o destinos no permitidos.
- Las credenciales de PostgreSQL del ejemplo no deben reutilizarse en un despliegue público.
- Gmail es opcional y está configurado en modo de lectura.

**No se recomienda exponer esta configuración directamente a Internet.** Un despliegue público requiere controles adicionales de red, validación de URL, gestión segura de secretos, límites de solicitudes y endurecimiento de la base de datos.

---

## Información del proyecto

**Proyecto académico:** Práctica de Agno n.º 2  
**Tema:** Interfaz propia sobre la API de AgentOS (Agno), con base vectorial y herramientas.  
**Repositorio:** https://github.com/Jaimeq2007/Pr-ctica-de-Agno-n.-2-
