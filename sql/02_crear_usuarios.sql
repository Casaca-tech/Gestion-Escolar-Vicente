-- ============================================================
-- Script 2: Creación de usuarios de base de datos (local y remoto)
-- IMPORTANTE: reemplace <PASSWORD_LOCAL> y <PASSWORD_REMOTO> por las
-- contraseñas reales ANTES de ejecutar. Deben coincidir con DB_PASSWORD
-- del archivo .env. No suba contraseñas reales a GitHub.
-- OJO: el usuario local es "gestion_l" con L minúscula.
-- ============================================================
CREATE USER IF NOT EXISTS 'gestion_l'@'localhost' IDENTIFIED BY '<PASSWORD_LOCAL>';   -- usuario local
CREATE USER IF NOT EXISTS 'gestion_r'@'%'         IDENTIFIED BY '<PASSWORD_REMOTO>';  -- usuario remoto
