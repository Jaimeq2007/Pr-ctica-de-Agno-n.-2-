"""Cliente de la API REST de AgentOS."""
import os

import requests

BASE_URL = os.getenv("AGENTOS_URL", "http://localhost:7777")
AGENT_ID = "profesor-idiomas"


class ApiError(Exception):
    def __init__(self, status: int, detalle):
        super().__init__(f"Error {status}: {detalle}")
        self.status = status


def _pedir(metodo: str, ruta: str, token: str | None = None, **kwargs):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    kwargs.setdefault("timeout", 180)
    try:
        r = requests.request(metodo, BASE_URL + ruta, headers=headers, **kwargs)
    except requests.RequestException as e:
        raise ApiError(0, f"No hay conexión con el backend ({e})")
    if not r.ok:
        try:
            detalle = r.json().get("detail", r.text)
        except ValueError:
            detalle = r.text
        raise ApiError(r.status_code, detalle)
    return r.json() if r.content else None


# ---- Autenticacion ----
def autenticar(accion: str, username: str, password: str):
    return _pedir("POST", f"/auth/{accion}", json={"username": username, "password": password})


# ---- Sesiones y runs ----
def listar_sesiones(token):
    return _pedir("GET", "/sessions", token, params={
        "type": "agent", "component_id": AGENT_ID, "limit": 50,
        "sort_by": "updated_at", "sort_order": "desc",
    })["data"]


def crear_sesion(token, nombre):
    return _pedir("POST", "/sessions", token, params={"type": "agent"},
                  json={"session_name": nombre, "agent_id": AGENT_ID})


def renombrar_sesion(token, session_id, nombre):
    return _pedir("POST", f"/sessions/{session_id}/rename", token,
                  params={"type": "agent"}, json={"session_name": nombre})


def eliminar_sesion(token, session_id):
    _pedir("DELETE", f"/sessions/{session_id}", token)


def historial(token, session_id):
    return _pedir("GET", f"/sessions/{session_id}/runs", token, params={"type": "agent"})


def ejecutar_run(token, session_id, mensaje):
    return _pedir("POST", f"/agents/{AGENT_ID}/runs", token, data={
        "message": mensaje, "session_id": session_id, "stream": "false",
    })


# ---- Base de conocimiento ----
def config_conocimiento(token):
    return _pedir("GET", "/knowledge/config", token)


def subir_documento(token, nombre, archivo, reader_id, chunker, chunk_size, chunk_overlap):
    datos = {"name": nombre, "chunk_size": chunk_size, "chunk_overlap": chunk_overlap}
    if reader_id:
        datos["reader_id"] = reader_id
    if chunker:
        datos["chunker"] = chunker
    return _pedir("POST", "/knowledge/content", token, data=datos,
                  files={"file": (archivo.name, archivo.getvalue(), archivo.type)})


def estado_documento(token, content_id):
    return _pedir("GET", f"/knowledge/content/{content_id}/status", token)


def listar_documentos(token):
    return _pedir("GET", "/knowledge/content", token, params={"limit": 50, "page": 1})["data"]


def eliminar_documento(token, content_id):
    _pedir("DELETE", f"/knowledge/content/{content_id}", token)


def buscar(token, consulta, max_results=5):
    return _pedir("POST", "/knowledge/search", token,
                  json={"query": consulta, "max_results": max_results})["data"]
