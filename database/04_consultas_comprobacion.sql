-- 04_consultas_comprobacion.sql  -  Consultas de comprobacion (HU06, HU07, HU08, RNF03)

-- C1 (HU06): indicadores de la ultima carga
SELECT c.id_carga, c.nombre_archivo, c.fecha_carga::date AS fecha, k.total_registros AS total, k.registros_validos AS validos,
       k.pct_validos, k.tasa_errores, k.completitud
FROM cargas c JOIN kpi_calidad k USING (id_carga)
ORDER BY c.fecha_carga DESC LIMIT 1;

-- C2 (HU08): historial de calidad por rango de fechas
SELECT c.id_carga, c.fecha_carga::date AS fecha, k.pct_validos, k.tasa_errores, k.completitud
FROM cargas c JOIN kpi_calidad k USING (id_carga)
WHERE c.fecha_carga BETWEEN '2026-03-01' AND '2026-03-25 23:59:59'
ORDER BY c.fecha_carga;

-- C3 (HU02-HU05, ISO/IEC 25012): hallazgos por regla, dimension y severidad
SELECT r.codigo, r.nombre, r.dimension_iso AS dimension, d.severidad, count(*) AS hallazgos
FROM calidad_dato d JOIN reglas r USING (id_regla)
GROUP BY r.codigo, r.nombre, r.dimension_iso, d.severidad
ORDER BY r.codigo;

-- C4 (HU07, trazabilidad): registros rechazados de la carga 1 con su valor original
SELECT numero_fila, campo, valor_original, mensaje
FROM calidad_dato
WHERE id_carga = 1 AND id_venta IS NULL
ORDER BY numero_fila LIMIT 6;

-- C5 (consistencia): cada venta guardada pertenece a una carga y a un producto del catalogo
SELECT count(*) AS ventas, count(id_carga) AS con_carga, count(id_producto) AS con_producto FROM ventas;
