"""RNF03 / DEC-04: contraseñas con hash y token JWT con dos roles. (Prototipo: Spike 4.)
En producción se recomienda bcrypt o Argon2; aquí se usa scrypt de la biblioteca estándar."""
import base64, hashlib, hmac, os
from datetime import datetime, timedelta, timezone
import jwt

ALGORITMO, MINUTOS = "HS256", 30
ROLES = {"administrador", "empleado"}


class ErrorAuth(Exception):
    def __init__(self, status: int, detalle: str):
        super().__init__(detalle); self.status, self.detalle = status, detalle


def _secreto():
    s = os.environ.get("JWT_SECRET")
    if not s:
        raise RuntimeError("Defina la variable de entorno JWT_SECRET.")
    return s


def hash_clave(clave: str, sal: bytes | None = None) -> str:
    sal = sal or os.urandom(16)
    h = hashlib.scrypt(clave.encode(), salt=sal, n=2**14, r=8, p=1)
    return "scrypt$" + base64.b64encode(sal).decode() + "$" + base64.b64encode(h).decode()


def verificar_clave(clave: str, guardado: str) -> bool:
    try:
        _, sal, _h = guardado.split("$")
        return hmac.compare_digest(hash_clave(clave, base64.b64decode(sal)), guardado)
    except ValueError:
        return False


def crear_token(email: str, rol: str, vence: datetime | None = None) -> str:
    if rol not in ROLES:
        raise ValueError("Rol no válido")
    exp = vence or datetime.now(timezone.utc) + timedelta(minutes=MINUTOS)
    return jwt.encode({"sub": email, "rol": rol, "exp": exp}, _secreto(), algorithm=ALGORITMO)


def verificar_token(token: str | None, roles: set | None = None) -> dict:
    if not token:
        raise ErrorAuth(401, "Falta el token")
    try:
        datos = jwt.decode(token, _secreto(), algorithms=[ALGORITMO])
    except jwt.ExpiredSignatureError:
        raise ErrorAuth(401, "Token vencido")
    except jwt.InvalidTokenError:
        raise ErrorAuth(401, "Token inválido")
    if roles and datos.get("rol") not in roles:
        raise ErrorAuth(403, "Rol sin permiso")
    return datos
