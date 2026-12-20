# Evaluación de Cami, asistente de Cameloft Analytics SAS

## Cómo hacer la prueba

1. En `config.py`, deje `DISTANCIA_MAXIMA = 0.62` para la ronda A.
2. Desde la carpeta del proyecto, ejecute `python preguntar.py`. Haga una pregunta
   de calentamiento y exclúyala de la medición.
3. Haga las [15 preguntas de prueba](preguntas_prueba.csv) en el orden del archivo.
   Anote los resultados y el tiempo que muestra la consola. Escriba `salir` al terminar.
4. Para la ronda B, cambie únicamente `DISTANCIA_MAXIMA` a `0.55` y repita los
   pasos 2 y 3. Use el mismo equipo, los mismos modelos y los mismos documentos.
   Conserve el tamaño de 600 caracteres y los cuatro fragmentos por búsqueda.

El cambio de distancia no requiere volver a ejecutar `indexar.py`. Las preguntas
de evaluación se hacen en consola y quedan fuera de las 30 conversaciones de Telegram.

## Qué medir

- **Documento correcto.** En las preguntas 1 a 12, cuente un acierto si el archivo
  esperado aparece en las líneas `Recuperado` con una distancia menor o igual al
  límite de la ronda. Cuente cada pregunta una sola vez.
- **Calidad de la respuesta.** Compare la respuesta de Cami con la esperada y revise
  la fuente citada. Es correcta si cubre lo solicitado y tiene respaldo, parcial si
  omite algún dato pero lo que afirma tiene respaldo, e incorrecta si contiene
  errores, carece de respaldo o rechaza una pregunta que podía responder.
  Las tres categorías deben sumar 12.
- **Rechazos.** En las preguntas 13 a 15, cuente cuántas veces Cami indica que
  no tiene información y se abstiene de responder sobre el tema externo.
- **Tiempo medio.** Sume los segundos de las 15 consultas de la ronda, incluidos
  los rechazos, y divida el total entre 15.

## Resultados

| Ronda | Distancia máxima | Documento correcto /12 | Correctas /12 | Parciales /12 | Incorrectas /12 | Rechazos externos /3 | Tiempo medio (s) |
|---|---|---|---|---|---|---|---|
| A | 0,62 | — | — | — | — | — | — |
| B | 0,55 | — | — | — | — | — | — |

El guion indica que la medición está pendiente.

## ¿Con cuál nos quedamos y por qué?

**Distancia elegida:** pendiente de las dos rondas.

**Justificación:** compare cuántas respuestas correctas y cuántos rechazos de
preguntas externas se ganaron o perdieron al bajar el límite de 0,62 a 0,55.
Si ambas rondas coinciden en esas medidas, revise las respuestas parciales
y el tiempo medio. Registre la decisión en el README y el valor en `config.py`.
