"""Crea o actualiza los usuarios de demostración con contraseña real (con hash). Uso: python -m app.seed
La contraseña se toma de DEMO_PASSWORD. CÁMBIELA antes de usar la plataforma con datos reales."""
import os
from sqlalchemy import select
from . import seguridad
from .db import Sesion, Usuario

USUARIOS = [("Administrador de prueba", "admin.prueba@tornicomple.test", "administrador"),
            ("Empleado de prueba 1", "empleado1.prueba@tornicomple.test", "empleado"),
            ("Empleado de prueba 2", "empleado2.prueba@tornicomple.test", "empleado")]


def main():
    clave = os.environ.get("DEMO_PASSWORD")
    if not clave or len(clave) < 8:
        raise SystemExit("Defina DEMO_PASSWORD (mínimo 8 caracteres) en el archivo .env")
    with Sesion() as s:
        for nombre, email, rol in USUARIOS:
            u = s.scalar(select(Usuario).where(Usuario.email == email))
            if u: u.password_hash, u.rol, u.activo = seguridad.hash_clave(clave), rol, True
            else: s.add(Usuario(nombre=nombre, email=email, rol=rol, password_hash=seguridad.hash_clave(clave)))
        s.commit()
    print("Usuarios de demostración listos:", ", ".join(e for _, e, _ in USUARIOS))


if __name__ == "__main__":
    main()
