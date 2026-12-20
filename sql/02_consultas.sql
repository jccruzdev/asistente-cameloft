-- Paso 2. Consultar las conversaciones de Cami en PostgreSQL.
-- Ejecute cada consulta por separado para ver su resultado.

-- 1. ¿Qué documentos se citan más?
-- Cada documento cuenta una sola vez por respuesta, aunque se citen varias páginas.
SELECT documento, COUNT(DISTINCT id) AS citas
FROM conversaciones
CROSS JOIN LATERAL unnest(documentos) AS fuente(documento)
GROUP BY documento
ORDER BY citas DESC, documento;

-- 2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?
-- Se divide la cantidad de preguntas sin respuesta entre el total del día en Colombia.
SELECT (fecha AT TIME ZONE 'America/Bogota')::date AS dia,
       ROUND(100.0 * COUNT(*) FILTER (WHERE NOT respondida) / COUNT(*), 2) AS porcentaje_sin_respuesta
FROM conversaciones
GROUP BY dia
ORDER BY dia;

-- 3. ¿Cuáles preguntas quedaron sin respuesta?
-- La distancia permite revisar qué tan cerca estuvo el fragmento más parecido.
SELECT fecha AT TIME ZONE 'America/Bogota' AS hora_local, pregunta, distancia
FROM conversaciones
WHERE NOT respondida
ORDER BY fecha, id;
