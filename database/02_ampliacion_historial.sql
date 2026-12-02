-- =====================================================================
-- 02_ampliacion_historial.sql  -  Migracion sobre la primera version.
-- Incorpora las entidades del diseno (Tabla 2 y DEC-03/DEC-06): reglas, cargas
-- y kpi_calidad; convierte calidad_dato en el registro de resultados de validacion;
-- agrega seguridad (hash de contrasena, roles) e indices para HU06-HU08.
-- =====================================================================

-- Seguridad de usuarios (RNF03, DEC-04)
ALTER TABLE usuarios ADD COLUMN password_hash VARCHAR(255);
ALTER TABLE usuarios ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE usuarios ADD CONSTRAINT ck_usuarios_rol CHECK (rol IN ('administrador', 'empleado'));

-- Catalogo de reglas de validacion (HU02-HU05)
CREATE TABLE reglas (
    id_regla SERIAL PRIMARY KEY,
    codigo VARCHAR(10) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    dimension_iso VARCHAR(50) NOT NULL,
    descripcion TEXT,
    parametro NUMERIC(6,2),
    activa BOOLEAN NOT NULL DEFAULT TRUE
);

-- Cargas de archivos (HU01, HU08)
CREATE TABLE cargas (
    id_carga SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    nombre_archivo VARCHAR(255) NOT NULL,
    fecha_carga TIMESTAMP NOT NULL DEFAULT now(),
    total_registros INTEGER NOT NULL CHECK (total_registros >= 0),
    estado VARCHAR(30) NOT NULL DEFAULT 'PROCESADA'
);

-- Indicadores agregados por carga (HU06, HU08)
CREATE TABLE kpi_calidad (
    id_kpi SERIAL PRIMARY KEY,
    id_carga INTEGER NOT NULL UNIQUE REFERENCES cargas(id_carga) ON DELETE CASCADE,
    total_registros INTEGER NOT NULL,
    registros_validos INTEGER NOT NULL,
    registros_con_error INTEGER NOT NULL,
    pct_validos NUMERIC(5,2) NOT NULL,
    tasa_errores NUMERIC(5,2) NOT NULL,
    completitud NUMERIC(5,2) NOT NULL,
    CONSTRAINT ck_kpi_total CHECK (registros_validos + registros_con_error = total_registros)
);

-- Trazabilidad: ventas y hallazgos ligados a la carga que los origino (HU07)
ALTER TABLE ventas ADD COLUMN id_carga INTEGER REFERENCES cargas(id_carga);
ALTER TABLE calidad_dato
    ADD COLUMN id_carga INTEGER REFERENCES cargas(id_carga),
    ADD COLUMN id_regla INTEGER REFERENCES reglas(id_regla),
    ADD COLUMN numero_fila INTEGER,
    ADD COLUMN campo VARCHAR(60),
    ADD COLUMN valor_original TEXT,
    ADD COLUMN severidad VARCHAR(10) CHECK (severidad IN ('ERROR', 'ALERTA')),
    ADD COLUMN mensaje VARCHAR(255);

-- Indices para consultas por fecha y por carga (HU08)
CREATE INDEX idx_cargas_fecha ON cargas (fecha_carga);
CREATE INDEX idx_ventas_carga ON ventas (id_carga);
CREATE INDEX idx_ventas_fecha ON ventas (fecha_transaccion);
CREATE INDEX idx_calidad_carga ON calidad_dato (id_carga);
CREATE INDEX idx_calidad_regla ON calidad_dato (id_regla);

-- Catalogo inicial de reglas
INSERT INTO reglas (codigo, nombre, dimension_iso, descripcion, parametro) VALUES
 ('R01', 'Formato de fecha',          'Exactitud',    'La fecha debe existir y tener formato DD/MM/AAAA.', NULL),
 ('R02', 'Registro duplicado',        'Consistencia', 'No debe haber dos registros con la misma fecha, producto, cantidad y valor.', NULL),
 ('R03', 'Campo obligatorio vacio',   'Completitud',  'Fecha, producto, cantidad y valor no pueden estar vacios.', NULL),
 ('R04', 'Valor atipico (IQR)',       'Exactitud',    'Monto fuera de [Q1 - k*IQR, Q3 + k*IQR]; se reporta como alerta.', 1.50),
 ('R05', 'Cantidad o precio no positivo', 'Exactitud','Cantidad y precio unitario deben ser mayores que cero.', NULL);

-- Perfiles de acceso (RNF03): la aplicacion no elimina datos; el lector no ve usuarios
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_calidad') THEN CREATE ROLE app_calidad NOLOGIN; END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'lector_calidad') THEN CREATE ROLE lector_calidad NOLOGIN; END IF;
END $$;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO app_calidad;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_calidad;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO lector_calidad;
REVOKE SELECT ON usuarios FROM lector_calidad;
