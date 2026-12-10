"""Interfaz propia (Streamlit) sobre la API de AgentOS."""
import re
import time

import streamlit as st

import api

st.set_page_config(page_title="Profesor de Idiomas", page_icon="🗣️", layout="wide")
estado = st.session_state

st.markdown("""<style>
.block-container {padding-top: 2.5rem; max-width: 1100px;}
.cabecera {background: linear-gradient(120deg,#4338ca,#7c3aed); color:#fff;
           padding:1.1rem 1.4rem; border-radius:14px; margin-bottom:1rem;}
.cabecera h2 {color:#fff; margin:0; padding:0;}
.cabecera p {margin:.3rem 0 0; opacity:.9;}
.chip {display:inline-block; background:rgba(255,255,255,.18); border-radius:999px;
       padding:.15rem .7rem; margin:.6rem .3rem 0 0; font-size:.82rem;}
</style>""", unsafe_allow_html=True)

NOMBRES_HERRAMIENTAS = {
    "web_search": "🌐 Búsqueda web",
    "search_news": "📰 Búsqueda de noticias",
    "leer_pagina_web": "📄 Lectura de página web",
    "search_knowledge_base": "📚 Base de conocimiento",
}

SUGERENCIAS = {
    "🌐 Buscar en la web": "Busca en la web dos recursos para practicar phrasal verbs y dame los enlaces.",
    "📚 Usar el material": "Según el material, ¿cómo digo mi edad en inglés?",
    "📄 Leer una página": "Lee https://en.wikipedia.org/wiki/English_grammar y crea 3 ejercicios.",
}


def cabecera():
    st.markdown("""<div class="cabecera"><h2>🗣️ Profesor de Idiomas</h2>
<p>Aprende idiomas con tu material y con información de la web.</p>
<span class="chip">🌐 Búsqueda web</span><span class="chip">📄 Lectura de páginas</span>
<span class="chip">📚 Base vectorial PgVector</span></div>""", unsafe_allow_html=True)


def mostrar_error(e: api.ApiError):
    if e.status == 401 and "token" in estado:
        estado.clear()
        st.rerun()
    st.error(str(e))


def pantalla_acceso():
    cabecera()
    for pestana, accion, etiqueta in zip(
        st.tabs(["Iniciar sesión", "Registrarse"]),
        ["login", "register"],
        ["Entrar", "Crear cuenta"],
    ):
        with pestana, st.form(accion):
            usuario = st.text_input("Usuario (mínimo 3 caracteres, sin espacios)")
            clave = st.text_input("Contraseña (mínimo 8 caracteres)", type="password")
            if st.form_submit_button(etiqueta, type="primary"):
                if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", usuario.strip()):
                    st.error("El usuario debe tener de 3 a 30 letras o números, sin espacios ni @.")
                    continue
                if len(clave) < 8:
                    st.error("La contraseña debe tener al menos 8 caracteres.")
                    continue
                try:
                    r = api.autenticar(accion, usuario.strip(), clave)
                    estado.token, estado.usuario = r["access_token"], r["username"]
                    st.rerun()
                except api.ApiError as e:
                    st.error(str(e))


def barra_sesiones():
    with st.sidebar:
        st.write(f"👤 **{estado.usuario}**")
        if st.button("Cerrar sesión", use_container_width=True):
            estado.clear()
            st.rerun()
        st.divider()
        try:
            if st.button("➕ Nueva conversación", type="primary", use_container_width=True):
                nueva = api.crear_sesion(estado.token, "Nueva conversación")
                estado.sesion = nueva["session_id"]
                st.rerun()
            sesiones = api.listar_sesiones(estado.token)
            st.subheader("Mis sesiones")
            for s in sesiones:
                sid = s["session_id"]
                activa = estado.get("sesion") == sid
                col1, col2 = st.columns([4, 1])
                nombre = s.get("session_name") or "Sin nombre"
                if activa:
                    estado.nombre_sesion = nombre
                if col1.button(("▶ " if activa else "") + nombre, key=f"abrir_{sid}",
                               use_container_width=True):
                    estado.sesion = sid
                    st.rerun()
                with col2.popover("⋮"):
                    nuevo = st.text_input("Nombre", value=nombre, key=f"nombre_{sid}")
                    if st.button("Renombrar", key=f"ren_{sid}") and nuevo.strip():
                        api.renombrar_sesion(estado.token, sid, nuevo.strip())
                        st.rerun()
                    if st.button("🗑️ Eliminar", key=f"del_{sid}"):
                        api.eliminar_sesion(estado.token, sid)
                        if activa:
                            estado.pop("sesion", None)
                        st.rerun()
        except api.ApiError as e:
            mostrar_error(e)


def detalles_run(run):
    """Muestra las herramientas usadas y lo que devolvieron."""
    herramientas = run.get("tools") or [
        m for m in (run.get("messages") or [])
        if m.get("role") == "tool" and not m.get("from_history")
    ] or estado.get("herramientas", {}).get(run.get("run_id"), [])
    if not herramientas:
        return
    nombres = [NOMBRES_HERRAMIENTAS.get(h.get("tool_name"), h.get("tool_name") or "herramienta")
               for h in herramientas]
    st.caption("Herramientas usadas: " + " · ".join(dict.fromkeys(nombres)))
    with st.expander("🔧 Ver detalle de las herramientas"):
        for nombre, h in zip(nombres, herramientas):
            st.markdown(f"**{nombre}** (`{h.get('tool_name')}`)")
            if h.get("tool_args"):
                st.json(h["tool_args"])
            st.text(str(h.get("result") or h.get("content") or "")[:1500])


def pestana_chat():
    sid = estado.get("sesion")
    if not sid:
        st.info("👈 Crea o abre una conversación en la barra lateral.")
        return
    try:
        runs = api.historial(estado.token, sid)
    except api.ApiError as e:
        mostrar_error(e)
        return
    caja = st.container(height=460)
    with caja:
        if not runs:
            st.markdown("#### ¿Qué quieres practicar hoy?")
            st.caption("Escribe un mensaje o prueba una de las sugerencias.")
        for run in runs:
            entrada = run.get("run_input")
            if entrada:
                st.chat_message("user", avatar="🧑‍🎓").write(entrada)
            with st.chat_message("assistant", avatar="👩‍🏫"):
                st.markdown(str(run.get("content") or ""))
                detalles_run(run)
    mensaje = None
    for columna, (etiqueta, texto) in zip(st.columns(len(SUGERENCIAS)), SUGERENCIAS.items()):
        if columna.button(etiqueta, use_container_width=True, help=texto):
            mensaje = texto
    mensaje = st.chat_input("Escribe tu mensaje") or mensaje
    if mensaje:
        caja.chat_message("user", avatar="🧑‍🎓").write(mensaje)
        try:
            with st.spinner("El profesor está pensando..."):
                respuesta = api.ejecutar_run(estado.token, sid, mensaje)
                estado.setdefault("herramientas", {})[respuesta.get("run_id")] = respuesta.get("tools") or []
                # La primera pregunta da nombre a la conversación
                if not runs and estado.get("nombre_sesion") == "Nueva conversación":
                    api.renombrar_sesion(estado.token, sid, mensaje[:35])
            st.rerun()
        except api.ApiError as e:
            mostrar_error(e)


def pestana_documentos():
    try:
        config = api.config_conocimiento(estado.token)
        readers = config.get("readers") or {}
        archivo = st.file_uploader("Documento", type=["pdf", "txt", "md"])
        if archivo:
            extension = archivo.name.rsplit(".", 1)[-1].lower()
            preferido = {"pdf": "pdf", "txt": "text", "md": "markdown"}[extension]
            reader_id = preferido if preferido in readers else None
            chunkers = (readers.get(reader_id) or {}).get("chunkers") or []
            indice = chunkers.index("RecursiveChunker") if "RecursiveChunker" in chunkers else 0
            chunker = st.selectbox("Estrategia de chunking", chunkers, index=indice) if chunkers else None
            c1, c2 = st.columns(2)
            tam = c1.number_input("Tamaño del fragmento (caracteres)", 200, 5000, 800, 100)
            solape = c2.number_input("Solapamiento (caracteres)", 0, 500, 100, 20)
            if st.button("Cargar en la base vectorial", type="primary"):
                r = api.subir_documento(estado.token, archivo.name, archivo, reader_id,
                                        chunker, int(tam), int(solape))
                with st.spinner("Fragmentando y generando embeddings..."):
                    for _ in range(90):
                        try:
                            info = api.estado_documento(estado.token, r["id"])
                        except api.ApiError as e:
                            if e.status != 404:  # 404: aun no se ha creado el registro
                                raise
                            info = {"status": "processing"}
                        if info["status"] in ("completed", "partial", "failed"):
                            break
                        time.sleep(1)
                if info["status"] == "completed":
                    st.success("Documento cargado.")
                else:
                    st.warning(f"Estado: {info['status']}. {info.get('status_message') or ''}")

        st.subheader("Documentos cargados")
        for d in api.listar_documentos(estado.token):
            c1, c2, c3 = st.columns([5, 2, 1])
            c1.write(d.get("name"))
            c2.write(d.get("status"))
            if c3.button("🗑️", key=f"doc_{d['id']}"):
                api.eliminar_documento(estado.token, d["id"])
                st.rerun()
    except api.ApiError as e:
        mostrar_error(e)


def pestana_recuperacion():
    st.caption("Comprueba qué pasajes devuelve la base vectorial antes de preguntarle al agente.")
    consulta = st.text_input("Consulta", placeholder="false friends: actually")
    if st.button("Buscar") and consulta.strip():
        try:
            resultados = api.buscar(estado.token, consulta.strip())
        except api.ApiError as e:
            mostrar_error(e)
            return
        if not resultados:
            st.warning("No se encontraron pasajes.")
        for i, r in enumerate(resultados, 1):
            with st.expander(f"Pasaje {i}: {r.get('name')}", expanded=i == 1):
                st.text(r.get("content"))
                st.json(r.get("meta_data") or {})


if "token" not in estado:
    pantalla_acceso()
else:
    barra_sesiones()
    cabecera()
    chat, docs, recuperacion = st.tabs(["💬 Chat", "📚 Documentos", "🔎 Probar recuperación"])
    with chat:
        pestana_chat()
    with docs:
        pestana_documentos()
    with recuperacion:
        pestana_recuperacion()
