-- Paso 1. Crear la tabla de conversaciones de Cami en PostgreSQL.
-- Ejecute este archivo en la base de datos cameloft antes de iniciar
-- el bot con la opción --registrar.
CREATE TABLE IF NOT EXISTS conversaciones (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha       timestamp without time zone DEFAULT now(),  -- fecha y hora del registro
    persona     uuid NOT NULL,                       -- código del usuario
    pregunta    text NOT NULL,
    respuesta   text NOT NULL,
    documentos  text[] NOT NULL,                     -- lista vacía si no hay fuentes
    distancia   numeric(4,3),                        -- mínima, o NULL si no hubo fragmentos
    respondida  boolean NOT NULL,                    -- verdadero si se citaron fuentes
    segundos    numeric(10,3) NOT NULL
);