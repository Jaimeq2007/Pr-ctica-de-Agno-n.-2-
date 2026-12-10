"""Registro e inicio de sesion: usuarios en PostgreSQL y tokens JWT."""
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError


class Credenciales(BaseModel):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=100)


def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000).hex()


def crear_router(db_url: str, jwt_secret: str) -> APIRouter:
    engine = create_engine(db_url)
    with engine.begin() as con:
        con.execute(text(
            "CREATE TABLE IF NOT EXISTS usuarios ("
            " username TEXT PRIMARY KEY,"
            " salt TEXT NOT NULL,"
            " password_hash TEXT NOT NULL,"
            " creado TIMESTAMPTZ DEFAULT now())"
        ))

    router = APIRouter(prefix="/auth", tags=["Autenticacion"])

    def token_para(username: str) -> dict:
        ahora = datetime.now(timezone.utc)
        token = jwt.encode(
            {"sub": username, "iat": ahora, "exp": ahora + timedelta(hours=8)},
            jwt_secret,
            algorithm="HS256",
        )
        return {"access_token": token, "token_type": "bearer", "username": username}

    @router.post("/register", status_code=201)
    def registrar(datos: Credenciales):
        username = datos.username.lower()
        salt = secrets.token_hex(16)
        try:
            with engine.begin() as con:
                con.execute(
                    text("INSERT INTO usuarios (username, salt, password_hash) VALUES (:u, :s, :h)"),
                    {"u": username, "s": salt, "h": _hash(datos.password, salt)},
                )
        except IntegrityError:
            raise HTTPException(409, "Ese usuario ya existe")
        return token_para(username)

    @router.post("/login")
    def iniciar_sesion(datos: Credenciales):
        username = datos.username.lower()
        with engine.connect() as con:
            fila = con.execute(
                text("SELECT salt, password_hash FROM usuarios WHERE username = :u"),
                {"u": username},
            ).fetchone()
        if not fila or not hmac.compare_digest(_hash(datos.password, fila[0]), fila[1]):
            raise HTTPException(401, "Usuario o contrasena incorrectos")
        return token_para(username)

    return router
