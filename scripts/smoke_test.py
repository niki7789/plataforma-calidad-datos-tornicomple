"""Prueba de humo de extremo a extremo contra la API en ejecución.
Uso:   python scripts/smoke_test.py            (API en http://localhost:8000)
       API_URL=http://otra:8000 DEMO_PASSWORD=... python scripts/smoke_test.py
Guarda una carga real en la base (datos_ejemplo/datos_sinteticos_5000.csv). Requiere:  pip install requests"""
import os, sys
from datetime import date
from pathlib import Path
import requests

API = os.environ.get("API_URL", "http://localhost:8000")
CLAVE = os.environ.get("DEMO_PASSWORD", "Cambiar#2026")
ARCHIVO = Path(__file__).resolve().parents[1] / "datos_ejemplo" / "datos_sinteticos_5000.csv"
fallos = 0


def prueba(nombre, condicion, detalle=""):
    global fallos
    print(("OK    " if condicion else "FALLA ") + nombre + (f"  -> {detalle}" if detalle and not condicion else ""))
    fallos += 0 if condicion else 1


def login(email, clave=CLAVE):
    return requests.post(f"{API}/auth/login", json={"email": email, "password": clave}, timeout=30)


prueba("La API responde", requests.get(f"{API}/salud", timeout=10).json().get("estado") == "ok")
prueba("Contraseña incorrecta -> 401", login("admin.prueba@tornicomple.test", "incorrecta").status_code == 401)
prueba("Sin token -> 401", requests.get(f"{API}/tablero", timeout=10).status_code == 401)
ra, re_ = login("admin.prueba@tornicomple.test"), login("empleado1.prueba@tornicomple.test")
prueba("Inicio de sesión administrador y empleado -> 200", ra.status_code == 200 and re_.status_code == 200, ra.text)
if ra.status_code != 200 or re_.status_code != 200:
    sys.exit("No se pudo iniciar sesión: revise DEMO_PASSWORD")
ha, he = {"Authorization": "Bearer " + ra.json()["token"]}, {"Authorization": "Bearer " + re_.json()["token"]}
prueba("Empleado en ruta de administrador -> 403", requests.get(f"{API}/admin/usuarios", headers=he, timeout=10).status_code == 403)
prueba("Administrador en ruta de administrador -> 200", requests.get(f"{API}/admin/usuarios", headers=ha, timeout=10).status_code == 200)
prueba("Formato no permitido -> 400", requests.post(f"{API}/cargas/validar", headers=he, files={"archivo": ("a.pdf", b"x")}, timeout=30).status_code == 400)
r = requests.post(f"{API}/cargas/validar", headers=he, files={"archivo": (ARCHIVO.name, ARCHIVO.read_bytes())}, timeout=120)
prueba("Validar 5.000 registros -> 200", r.status_code == 200, r.text[:200])
v = r.json()
prueba("El archivo tiene 5000 registros y hallazgos", v["kpi"]["total"] == 5000 and v["total_hallazgos"] > 0)
prueba("Los indicadores son coherentes", abs(v["kpi"]["pct_validos"] + v["kpi"]["tasa_errores"] - 100) < 0.02)
c = requests.post(f"{API}/cargas/confirmar", headers=he, timeout=120)
prueba("Confirmar y guardar -> 200", c.status_code == 200, c.text[:200])
prueba("Confirmar de nuevo sin validar -> 409", requests.post(f"{API}/cargas/confirmar", headers=he, timeout=30).status_code == 409)
t = requests.get(f"{API}/tablero", headers=he, timeout=30).json()
prueba("El tablero muestra la carga guardada", c.ok and t["ultima"] and t["ultima"]["id_carga"] == c.json()["id_carga"])
h = requests.get(f"{API}/reportes/historial", params={"desde": "2026-01-01", "hasta": date.today().isoformat()}, headers=he, timeout=30).json()
prueba("El historial incluye la carga", c.ok and any(x["id_carga"] == c.json()["id_carga"] for x in h["cargas"]))
print("\nRESULTADO:", "todo correcto" if not fallos else f"{fallos} prueba(s) con falla")
sys.exit(1 if fallos else 0)
