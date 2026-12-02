-- =====================================================================
-- 01_crear_tablas.sql  -  Base de datos ferreteriatornicomple_db (PostgreSQL)
-- Primera version del modelo (Actividad 5, Corte 2).
-- =====================================================================

-- 1. Ventas
CREATE TABLE ventas (
    id_venta SERIAL PRIMARY KEY,
    fecha_transaccion DATE NOT NULL,
    producto_descripcion VARCHAR(255) NOT NULL,
    cantidad INT CHECK (cantidad > 0),
    precio_unitario DECIMAL(10,2) CHECK (precio_unitario > 0),
    valor_total DECIMAL(12,2) NOT NULL,
    estado VARCHAR(50) DEFAULT 'VALIDADO'
);

-- 2. Costos
CREATE TABLE costos (
    id_costo SERIAL PRIMARY KEY,
    fecha_factura DATE NOT NULL,
    proveedor VARCHAR(255) NOT NULL,
    concepto VARCHAR(255) NOT NULL,
    cantidad_lote INT CHECK (cantidad_lote > 0),
    costo_total DECIMAL(12,2) CHECK (costo_total > 0)
);

-- 3. Usuarios
CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    rol VARCHAR(50) NOT NULL
);

-- 4. Productos
CREATE TABLE productos (
    id_producto SERIAL PRIMARY KEY,
    descripcion VARCHAR(255) UNIQUE,
    precio_unitario NUMERIC(10,2),
    stock INTEGER
);
ALTER TABLE ventas ADD COLUMN id_producto INTEGER REFERENCES productos(id_producto);

-- 5. Calidad del dato (hallazgos por venta)
CREATE TABLE calidad_dato (
    id_calidad SERIAL PRIMARY KEY,
    id_venta INTEGER REFERENCES ventas(id_venta),
    tipo_error VARCHAR(100),
    dimension_iso VARCHAR(50),
    fecha_deteccion TIMESTAMP
);
