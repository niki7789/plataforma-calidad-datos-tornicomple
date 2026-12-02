"""API REST de la plataforma (FastAPI). Documentación interactiva en /docs."""
import os
from datetime import date
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import select
from . import seguridad, servicio
from .db import Sesion, Usuario
from .validacion import ErrorArchivo, leer_archivo, validar

app = FastAPI(title="Plataforma de validación de datos - Ferretería Tornicomple", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:8080,http://localhost:5173").split(","),
                   allow_methods=["*"], allow_headers=["*"])
esquema = HTTPBearer(auto_error=False)
PENDIENTES: dict = {}          # validaciones esperando confirmación: {email: (nombre_archivo, resultado)}
MAX_HALLAZGOS_RESPUESTA = 1000


class Login(BaseModel):
    email: str
    password: str


class NuevoUsuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    rol: str
    password: str = Field(min_length=8)


def usuario_actual(cred: HTTPAuthorizationCredentials | None = Depends(esquema)) -> dict:
    try:
        return seguridad.verificar_token(cred.credentials if cred else None)
    except seguridad.ErrorAuth as e:
        raise HTTPException(e.status, e.detalle)


def solo_admin(u: dict = Depends(usuario_actual)) -> dict:
    if u.get("rol") != "administrador":
        raise HTTPException(403, "Rol sin permiso")
    return u


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.post("/auth/login")
def login(datos: Login):
    with Sesion() as s:
        u = s.scalar(select(Usuario).where(Usuario.email == datos.email.strip().lower(), Usuario.activo))
        if not u or not u.password_hash or not seguridad.verificar_clave(datos.password, u.password_hash):
            raise HTTPException(401, "Credenciales incorrectas")
        return {"token": seguridad.crear_token(u.email, u.rol), "rol": u.rol, "nombre": u.nombre}


@app.post("/cargas/validar")
async def validar_carga(archivo: UploadFile = File(...), u: dict = Depends(usuario_actual)):
    try:
        df = leer_archivo(await archivo.read(), archivo.filename or "")
    except ErrorArchivo as e:
        raise HTTPException(400, str(e))
    res = validar(df)
    PENDIENTES[u["sub"]] = (archivo.filename or "archivo", res)
    h = res.hallazgos
    return {"archivo": archivo.filename, "kpi": res.kpi, "total_hallazgos": len(h),
            "hallazgos": h.head(MAX_HALLAZGOS_RESPUESTA).astype(object).where(h.head(MAX_HALLAZGOS_RESPUESTA).notna(), "").to_dict("records")}


@app.post("/cargas/confirmar")
def confirmar(u: dict = Depends(usuario_actual)):
    if u["sub"] not in PENDIENTES:
        raise HTTPException(409, "No hay una validación pendiente de confirmar")
    nombre, res = PENDIENTES.pop(u["sub"])
    with Sesion() as s:
        uid = s.scalar(select(Usuario.id_usuario).where(Usuario.email == u["sub"]))
        return {"id_carga": servicio.guardar_carga(s, uid, nombre, res), "registros_guardados": len(res.validos)}


@app.get("/tablero")
def tablero(u: dict = Depends(usuario_actual)):
    with Sesion() as s:
        return servicio.tablero(s)


@app.get("/reportes/historial")
def reporte(desde: date, hasta: date, u: dict = Depends(usuario_actual)):
    if hasta < desde:
        raise HTTPException(400, "La fecha final es anterior a la inicial")
    with Sesion() as s:
        return servicio.historial(s, desde, hasta)


@app.get("/admin/usuarios")
def usuarios(u: dict = Depends(solo_admin)):
    with Sesion() as s:
        return servicio.listar_usuarios(s)


@app.post("/admin/usuarios", status_code=201)
def crear_usuario(n: NuevoUsuario, u: dict = Depends(solo_admin)):
    if n.rol not in seguridad.ROLES:
        raise HTTPException(400, "Rol no válido")
    with Sesion() as s:
        if s.scalar(select(Usuario).where(Usuario.email == n.email.strip().lower())):
            raise HTTPException(409, "Ya existe un usuario con ese correo")
        s.add(Usuario(nombre=n.nombre, email=n.email.strip().lower(), rol=n.rol, password_hash=seguridad.hash_clave(n.password)))
        s.commit()
    return {"estado": "creado"}
