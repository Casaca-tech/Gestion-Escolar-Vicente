-- ============================================================
-- Script 3: Asignación de permisos sobre la base de datos
-- ============================================================
GRANT ALL PRIVILEGES ON gestion_escolar.* TO 'gestion_l'@'localhost';
GRANT ALL PRIVILEGES ON gestion_escolar.* TO 'gestion_r'@'%';

-- Aplicar cambios
FLUSH PRIVILEGES;

-- Verificación
SHOW GRANTS FOR 'gestion_l'@'localhost';
