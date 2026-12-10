# Práctica de Agno n.º 2: interfaz propia sobre la API de AgentOS

Profesor de idiomas con interfaz en Streamlit, API de AgentOS, autenticación JWT,
PgVector y herramientas.

## Ejecución (Windows, PowerShell)

Requisitos: Python 3.10+, Docker Desktop abierto y una clave de Gemini.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # va en JWT_SECRET
notepad .env
docker compose up -d
cd backend
python agentos.py
```

En otra terminal, desde la carpeta del proyecto:

```powershell
.venv\Scripts\activate
streamlit run frontend/app.py
```

- Interfaz: http://localhost:8501
- API: http://localhost:7777/docs

## Prueba
1. Regístrate.
2. En **Documentos**, carga `docs/ingles.pdf`.
3. En **Probar recuperación**, busca `How do I say my age in English?`.
4. Crea una conversación, pregunta, renómbrala y elimínala.

## Informe
Guarda las capturas en `informe/capturas/` con los nombres que indica el PDF,
pon el enlace del repositorio en `informe/generar_informe.py` y ejecuta
`python informe/generar_informe.py`.

## Nota de seguridad
Proyecto para uso local. No lo expongas a internet: la herramienta `leer_pagina_web`
abre cualquier URL y las credenciales de la base de datos son de ejemplo.
