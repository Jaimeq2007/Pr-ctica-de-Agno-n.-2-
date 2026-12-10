"""Genera el informe PDF. Pon tus capturas en informe/capturas y ejecuta:
python informe/generar_informe.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

# >>> EDITA ESTO con el enlace de tu repositorio de la práctica 2
REPOSITORIO = "PENDIENTE: pega aquí el enlace de tu repositorio"

AQUI = Path(__file__).parent
est = getSampleStyleSheet()
for nombre in ("Title", "Heading1", "Heading2", "BodyText"):
    est[nombre].spaceAfter = 8
contenido = []


def h1(t): contenido.append(Paragraph(t, est["Heading1"]))
def h2(t): contenido.append(Paragraph(t, est["Heading2"]))
def p(t): contenido.append(Paragraph(t, est["BodyText"]))


def codigo(t):
    caja = Table([[Preformatted(t, est["Code"])]], colWidths=[16 * cm])
    caja.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke)]))
    contenido.extend([caja, Spacer(1, 8)])


def captura(archivo, titulo):
    ruta = AQUI / "capturas" / archivo
    if ruta.exists():
        ancho, alto = ImageReader(str(ruta)).getSize()
        escala = min(16 * cm / ancho, 20 * cm / alto)
        contenido.append(Image(str(ruta), ancho * escala, alto * escala))
    else:
        hueco = Table([[Paragraph(escape(f"PENDIENTE: guarda la captura como capturas/{archivo}"),
                                  est["BodyText"])]], colWidths=[16 * cm], rowHeights=[5 * cm])
        hueco.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1, colors.grey),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
        contenido.append(hueco)
    contenido.extend([Paragraph(f"<i>{titulo}</i>", est["BodyText"]), Spacer(1, 10)])


# Portada
contenido.append(Spacer(1, 4 * cm))
for linea in ("Facultad de Ciencias de la Vida y Tecnología", "Carrera de Software",
              "Perspectiva de la Inteligencia Artificial"):
    contenido.append(Paragraph(linea, est["Heading2"]))
contenido.append(Spacer(1, 2 * cm))
contenido.append(Paragraph("Práctica #2: Interfaz propia sobre la API de AgentOS (Agno) "
                           "con base vectorial real y herramientas", est["Title"]))
contenido.append(Spacer(1, 3 * cm))
p("<b>Estudiante:</b> Jaime Joustin Quijije Suárez")
p("<b>Docente:</b> Ing. Israel Gómez Calderón, Mg.")
p(f"<b>Repositorio:</b> {escape(REPOSITORIO)}")
contenido.append(PageBreak())

h1("1. Objetivo y arquitectura")
p("Construir una interfaz propia en Streamlit que consuma la API REST de AgentOS para un agente "
  "profesor de idiomas, con autenticación, gestión de sesiones, base vectorial persistente y herramientas.")
tabla = Table([
    ["Componente", "Tecnología"],
    ["Interfaz", "Streamlit (localhost:8501)"],
    ["Backend", "Agno AgentOS sobre FastAPI (localhost:7777)"],
    ["Autenticación", "Tabla usuarios, PBKDF2 y tokens JWT"],
    ["Modelo", "Gemini (gemini-3.5-flash-lite)"],
    ["Embeddings", "gemini-embedding-001, 1536 dimensiones"],
    ["Base vectorial", "PostgreSQL + PgVector (Docker, puerto 5533, volumen persistente)"],
    ["Chunking", "RecursiveChunker, 800 caracteres, solapamiento 100"],
    ["Herramientas", "WebSearchTools y leer_pagina_web"],
], colWidths=[4 * cm, 12 * cm])
tabla.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey)]))
contenido.append(tabla)

h1("2. Instalación")
p("Requisitos: Python 3.10 o superior, Docker Desktop y una clave de API de Gemini.")
h2("2.1 Entorno y dependencias (PowerShell)")
codigo("python -m venv .venv\n.venv\\Scripts\\activate\npip install -r requirements.txt")
h2("2.2 Variables de entorno")
codigo("copy .env.example .env\npython -c \"import secrets; print(secrets.token_hex(32))\"\n"
       "notepad .env")
p("En el archivo .env se colocan GOOGLE_API_KEY y JWT_SECRET (el texto generado).")
h2("2.3 Base de datos vectorial")
codigo("docker compose up -d\ndocker ps")
captura("01_docker.png", "Figura 1. Contenedor de PgVector en ejecución.")

h1("3. Backend con AgentOS")
codigo("cd backend\npython agentos.py")
captura("02_backend.png", "Figura 2. Servidor AgentOS iniciado.")
p("La documentación de la API está en http://localhost:7777/docs. Para probar rutas protegidas, "
  "se obtiene un token con POST /auth/login y se pega en el botón Authorize.")
captura("03_docs.png", "Figura 3. Endpoints de AgentOS en /docs.")
h2("3.1 Endpoints utilizados por la interfaz")
codigo("POST   /auth/register            POST   /auth/login\n"
       "GET    /sessions                 POST   /sessions\n"
       "GET    /sessions/{id}/runs       POST   /sessions/{id}/rename\n"
       "DELETE /sessions/{id}            POST   /agents/profesor-idiomas/runs\n"
       "GET    /knowledge/config         POST   /knowledge/content\n"
       "GET    /knowledge/content        GET    /knowledge/content/{id}/status\n"
       "DELETE /knowledge/content/{id}   POST   /knowledge/search")

h1("4. Interfaz propia")
p("En una segunda terminal, con el entorno activado:")
codigo("streamlit run frontend/app.py")
captura("04_registro.png", "Figura 4. Registro de usuario.")
captura("05_login.png", "Figura 5. Inicio de sesión.")
captura("06_chat.png", "Figura 6. Conversación con el agente.")

h1("5. Sesiones e historial")
captura("07_sesiones.png", "Figura 7. Creación y listado de sesiones.")
captura("08_renombrar.png", "Figura 8. Renombrar una sesión.")
captura("09_eliminar.png", "Figura 9. Lista después de eliminar una sesión.")
captura("10_historial.png", "Figura 10. Historial al volver a abrir una sesión.")

h1("6. Base de conocimiento vectorial")
p("Desde la pestaña Documentos se carga docs/ingles.pdf. El texto se divide en fragmentos de 800 "
  "caracteres con 100 de solapamiento, para conservar el contexto entre fragmentos vecinos, y cada "
  "uno se convierte en un vector de 1536 dimensiones. La búsqueda es híbrida (semántica y por palabras).")
captura("11_carga.png", "Figura 11. Documento cargado desde la interfaz.")
h2("6.1 Contenido de la base vectorial")
codigo('docker exec -it pgvector_p2 psql -U ai -d ai -c "SELECT name, left(content,60) AS texto,\n'
       ' vector_dims(embedding) AS dims FROM ai.idiomas_p2 LIMIT 10;"')
captura("12_vectorial.png", "Figura 12. Fragmentos y dimensiones en PgVector.")
h2("6.2 Verificación de la recuperación")
pruebas = Table([
    ["Consulta", "Pasaje esperado del PDF"],
    ["How do I say my age in English?", "Sección 7: I am 20 years old"],
    ["Structure of the third conditional", "Sección 5: If + past perfect, would have + participle"],
    ["Meaning of give up", "Sección 9: stop trying"],
], colWidths=[6.5 * cm, 9.5 * cm])
pruebas.setStyle(
    TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey)]))
contenido.extend([pruebas, Spacer(1, 8)])
captura("13_recuperacion_1.png", "Figura 13. Recuperación: expresar la edad.")
captura("14_recuperacion_2.png", "Figura 14. Recuperación: tercer condicional.")
captura("15_recuperacion_3.png", "Figura 15. Recuperación: give up.")
captura("16_agente_rag.png", "Figura 16. El agente responde usando la base de conocimiento.")

h1("7. Herramientas del agente")
p("Se pide al agente: <i>Busca en la web dos recursos para practicar phrasal verbs.</i> "
  "El desplegable Herramientas usadas muestra la invocación.")
captura("17_herramienta.png", "Figura 17. Uso de la búsqueda web.")

h1("8. Conclusiones")
for c in (
    "Consumir la API REST de AgentOS separa la interfaz del agente: cualquier cliente que envíe "
    "peticiones HTTP puede usar el mismo backend.",
    "AgentOS ofrece sesiones, runs y gestión del conocimiento; el registro de usuarios tuvo que "
    "implementarse aparte y conectarse mediante JWT.",
    "PgVector con un volumen de Docker conserva los embeddings entre reinicios, a diferencia de una "
    "base temporal.",
    "El tamaño de fragmento y el solapamiento influyen en lo que el agente recupera, por lo que "
    "conviene probar la búsqueda por separado antes de evaluar las respuestas.",
    "Las respuestas del modelo pueden contener imprecisiones y deben revisarse.",
):
    p("• " + c)

h1("9. Referencias")
for url in ("https://docs.agno.com/reference-api/overview",
            "https://docs.agno.com/reference/agent-os/jwt-middleware",
            "https://docs.agno.com/examples/agent-os/knowledge/rest-api-knowledge"):
    p(url)

SimpleDocTemplate(str(AQUI / "Informe_Practica2.pdf"), pagesize=A4).build(contenido)
print("Informe generado: informe/Informe_Practica2.pdf")
