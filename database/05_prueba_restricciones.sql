-- 05_prueba_restricciones.sql  -  Las restricciones de la base rechazan datos invalidos (RNF03, calidad estructural)
\set ON_ERROR_STOP off
INSERT INTO ventas (fecha_transaccion, producto_descripcion, cantidad, precio_unitario, valor_total) VALUES ('2026-03-15', 'Producto de prueba', -5, 18500, 92500);
INSERT INTO usuarios (nombre, email, rol) VALUES ('Prueba rol', 'rol.invalido@tornicomple.test', 'visitante');
INSERT INTO usuarios (nombre, email, rol) VALUES ('Duplicado', 'admin.prueba@tornicomple.test', 'empleado');
INSERT INTO kpi_calidad (id_carga, total_registros, registros_validos, registros_con_error, pct_validos, tasa_errores, completitud) VALUES (1, 150, 100, 10, 66.67, 6.67, 100);
