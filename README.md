# Plataforma de validación automática de calidad estructural de datos financieros

Trabajo de Grado I · Ingeniería de Sistemas · UNIAJC · Metodología Extreme Programming (XP)
**Caso:** Ferretería Tornicomple, Santiago de Cali.
**Equipo:** Liseth Valentina Mosquera Florez, Nicolas Galindo Valdiri, Jairo Hernan Zapata.

La plataforma recibe archivos de ventas (`.xlsx` o `.csv`), aplica cinco reglas de calidad basadas en ISO/IEC 25012,
muestra los errores y alertas encontrados, calcula indicadores de calidad y guarda en PostgreSQL solo los registros válidos
que el usuario confirma. Incluye tablero de control, reportes históricos y dos roles (administrador y empleado).

## Qué hace (historias de usuario)

| Historia | Funcionalidad |
|---|---|
| HU01 | Cargar un archivo `.xlsx` o `.csv` (máx. 10 MB) |
| HU02 | R01: fechas inexistentes o con formato distinto a DD/MM/AAAA |
| HU03 | R02: registros duplicados |
| HU04 | R03: campos obligatorios vacíos · R05: cantidad o precio no positivo o no numérico |
| HU05 | R04: valores atípicos por rango intercuartílico (k = 1,5), reportados como **alerta** |
| HU06 | Indicadores: % de registros válidos, tasa de errores y completitud |
| HU07 | Confirmar y guardar solo los registros válidos, con los hallazgos y su valor original |
| HU08 | Reporte histórico de calidad por rango de fechas |
| RNF03 | Contraseñas con hash, token JWT (30 min) y roles |
| RNF04 | 5.000 registros validados en menos de 5 s |

## Estructura

```
backend/      API en FastAPI + motor de validación (Pandas) + persistencia (SQLAlchemy) + pruebas (pytest)
frontend/     Interfaz en React + TypeScript + Vite (5 pantallas)
database/     Scripts SQL 01 a 05 (tablas, ampliación, datos de prueba, consultas y pruebas de restricciones)
datos_ejemplo/  Archivo sintético de 5.000 registros con errores sembrados (.xlsx y .csv)
scripts/      Prueba de humo de extremo a extremo (smoke_test.py)
docs/         Plantilla del registro de programación en pareja (XP)
```

## Cómo ejecutarlo

### Opción A: Docker (recomendada)

Requisitos: Docker Desktop (o Docker Engine con Compose).

```bash
cp .env.example .env          # en Windows: copy .env.example .env
# Edite .env y cambie POSTGRES_PASSWORD, JWT_SECRET y DEMO_PASSWORD
docker compose up --build
```

Cuando termine de iniciar:

| Servicio | Dirección |
|---|---|
| Interfaz web | http://localhost:8080 |
| API y documentación interactiva | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 (base `ferreteriatornicomple_db`, usuario `postgres`) |

**Usuarios de demostración** (la contraseña es el valor de `DEMO_PASSWORD` de su `.env`):

| Correo | Rol |
|---|---|
| admin.prueba@tornicomple.test | administrador |
| empleado1.prueba@tornicomple.test | empleado |

La primera vez, la base se crea con los scripts `database/01`, `02` y `03` (incluye datos sintéticos de demostración
para que el tablero y los reportes tengan información). Para empezar de cero: `docker compose down -v`.

**Probarlo:** inicie sesión → *Cargar archivo* → seleccione `datos_ejemplo/datos_sinteticos_5000.xlsx` → revise los hallazgos →
*Confirmar y guardar* → vea el *Tablero de control* y los *Reportes históricos*.

### Opción B: manual (sin Docker)

Requisitos: Python 3.12+, Node 20+ y PostgreSQL 16+.

```bash
# 1. Base de datos
createdb -U postgres ferreteriatornicomple_db
for f in 01_crear_tablas 02_ampliacion_historial 03_datos_prueba; do psql -U postgres -d ferreteriatornicomple_db -f database/$f.sql; done

# 2. Backend
cd backend
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg://postgres:SU_CLAVE@localhost:5432/ferreteriatornicomple_db
export JWT_SECRET=una-cadena-larga-y-aleatoria-de-32-o-mas-caracteres
export DEMO_PASSWORD=Cambiar#2026
python -m app.seed                                        # crea los usuarios de demostración con hash
uvicorn app.main:app --reload --port 8000

# 3. Frontend (otra terminal)
cd frontend
npm install
npm run dev                                               # http://localhost:5173
```

(En Windows PowerShell use `$env:NOMBRE="valor"` en lugar de `export`.)

## Pruebas

```bash
cd backend
pip install -r requirements.txt
JWT_SECRET=secreto-de-prueba-0123456789abcdef pytest --cov=app --cov-report=term-missing
```

31 pruebas automáticas cubren lectura de archivos (HU01), reglas R01 a R05 (HU02 a HU05), indicadores (HU06), seguridad (RNF03)
y el límite de 5 s para 5.000 registros (RNF04). Con la aplicación en marcha, la prueba de humo recorre el flujo completo
(inicio de sesión, roles, validación, confirmación, tablero e historial):

```bash
pip install requests
DEMO_PASSWORD=la_misma_de_su_env python scripts/smoke_test.py
```

> La prueba de humo guarda una carga real (≈4.700 ventas) en la base.

## Estado de verificación (léalo antes de entregar)

| Componente | Estado |
|---|---|
| Motor de validación, indicadores y seguridad | **Probado**: 31 pruebas automáticas aprobadas |
| Scripts SQL 01 a 04 en PostgreSQL 16 | **Ejecutados sin errores** en una base nueva |
| Compatibilidad de lo que produce el motor con la base | **Comprobada**: las ventas y hallazgos del archivo de 5.000 registros se insertaron cumpliendo todas las restricciones |
| API FastAPI, persistencia SQLAlchemy, interfaz React, Docker | **Escritos, no ejecutados todavía**: el entorno donde se construyó no tenía esos paquetes ni acceso a internet. Ejecute `docker compose up --build` y luego `scripts/smoke_test.py`; si algo falla, el mensaje de error indica dónde corregir |

## Notas de seguridad

- Cambie `POSTGRES_PASSWORD`, `JWT_SECRET` y `DEMO_PASSWORD`. No suba `.env` a GitHub (ya está en `.gitignore`).
- Las contraseñas se guardan con hash scrypt. Para producción se recomienda bcrypt o Argon2 (decisión DEC-04).
- Los datos de `database/03_datos_prueba.sql` y `datos_ejemplo/` son sintéticos. Use datos reales solo con el aval de la
  ferretería y anonimizados (Ley 1581 de 2012).
- La aplicación debería conectarse con el perfil `app_calidad` (sin permiso de borrado) en lugar de `postgres`; el script
  `database/02_ampliacion_historial.sql` lo crea sin inicio de sesión (asígnele una contraseña y úselo en `DATABASE_URL`).

## Subir el proyecto a GitHub

1. Cree un repositorio vacío en https://github.com/new (sin README ni .gitignore). Elija **privado** si contiene información del trabajo.
2. En la carpeta del proyecto:

```bash
git init -b main
git add .
git status                      # compruebe que .env NO aparece en la lista
git commit -m "Versión inicial de la plataforma de validación de datos"
git remote add origin https://github.com/SU_USUARIO/NOMBRE_DEL_REPOSITORIO.git
git push -u origin main
```

3. En XP se esperan commits frecuentes: cada integrante debe hacer sus propios commits con mensajes claros, y registrar las
   sesiones de programación en pareja en `docs/registro_programacion_en_pareja.md`. El flujo de integración continua
   (`.github/workflows/ci.yml`) ejecutará las pruebas en cada envío.

## Documentación del proyecto

El diseño, las decisiones (DEC-01 a DEC-09), los spikes y la trazabilidad están en el documento del Trabajo de Grado.
