# Cami · Asistente de Cameloft Analytics SAS

Cami responde preguntas en Telegram sobre los servicios, los precios de referencia y la forma de trabajo de Cameloft Analytics. Busca la información en los documentos de la empresa y muestra las fuentes consultadas para que el cliente pueda comprobar la respuesta.

## 1. Haga una pregunta en Telegram

1. Abra el chat de Cami y escriba `/start`. Si la conversación se va a guardar, verá un aviso. Evite compartir datos personales.
2. Toque uno de los botones o escriba su pregunta con sus propias palabras.
3. Lea la respuesta y revise la fuente que aparece al final. Para terminar, pulse **🚪 Salir**. Puede volver con `/start`.

**Ejemplo de consulta**

> **Cliente** — ¿Cuántas fuentes de datos puedo conectar a Tablero Express y cuánto tarda la implementación?
>
> **Cami** — Puede conectar una o dos fuentes de datos. La implementación suele tardar entre dos y cuatro semanas.
>
> 📄 *Fuente de referencia — Portafolio de servicios de Cameloft Analytics.*

## 2. ¿Cómo encuentra la respuesta?

El programa divide los archivos Word y PDF en fragmentos y conserva su página o sección. Cami busca por significado. Por ejemplo, si usted pregunta «¿cuánto se demora?», puede encontrar un texto que diga «duración orientativa».

```mermaid
flowchart TD
    A[Pregunta en Telegram] --> B[Buscar fragmentos relacionados en ChromaDB]
    B --> C{¿Hay información suficiente?}
    C -->|Sí| D[Responder y mostrar las fuentes consultadas]
    C -->|No| E[Indicar que falta información]
    D --> F{¿Está activo el registro?}
    E --> F
    F -->|Sí| G[Guardar la consulta en PostgreSQL]
    F -->|No| H[Continuar sin guardar la consulta]
```

## 3. ¿Cómo lee una página escaneada?

Un escaneo es como una fotografía de una hoja. El **reconocimiento óptico de caracteres (OCR)** convierte las letras de esa imagen en texto que se puede buscar.

1. El programa intenta leer cada página del PDF.
2. Si no encuentra texto, convierte la página en imagen y **Gemma 3** transcribe lo que ve.
3. Guarda la transcripción con el nombre del archivo y la página. Así puede reutilizarla en cada consulta.

La matrícula mercantil escaneada aportó **18 fragmentos** en la copia revisada. Conviene comprobar nombres y cifras en el original. Una imagen borrosa puede producir errores y un encabezado seleccionable puede impedir que se active el OCR.

## 4. ¿Qué información se guarda y dónde?

| Base de datos | Qué guarda | Para qué se usa |
|---|---|---|
| **ChromaDB** | Fragmentos de los documentos, su procedencia y una representación numérica de su significado. | Encontrar los textos relacionados con una pregunta. |
| **PostgreSQL** | Una fila por cada consulta procesada en Telegram cuando el registro está activo. | Revisar qué se consulta, qué queda sin respuesta y cuánto tarda Cami. |

**Así se registra una pregunta en PostgreSQL**

1. La tabla `conversaciones` guarda la fecha, la hora y un código que permite distinguir participantes sin guardar su nombre de usuario.
2. Guarda la pregunta, la respuesta y las fuentes. Si Cami rechaza la consulta, la lista de fuentes queda vacía y se marca como **sin respuesta**.
3. Anota los segundos que tardó Cami y la distancia al texto más parecido. Una distancia baja indica semejanza, pero no garantiza que el texto contenga la respuesta.

El mensaje se guarda tal como se escribió. **Salir** detiene la sesión y conserva los registros anteriores.

## 5. ¿Cómo se revisan los resultados?

Las [tres consultas del taller](sql/02_consultas.sql) muestran los documentos más citados, el porcentaje diario de preguntas sin respuesta y cuáles quedaron pendientes. Se requieren 30 preguntas de al menos cinco personas. Las [15 preguntas de evaluación](evaluacion/preguntas_prueba.csv) se hacen aparte, en consola.

<details>
<summary><strong>Guía de instalación para quien administra el bot</strong></summary>

### Preparar el equipo

Instale Python 3.12 y Ollama. Abra Git Bash en la carpeta del proyecto y ejecute lo siguiente en Windows.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
ollama pull embeddinggemma
ollama pull gemma3:4b
```

Guarde en `.env` el token de [BotFather](https://t.me/BotFather) en la variable `TELEGRAM_TOKEN`. Mantenga ese archivo fuera de GitHub.

### Preparar los documentos y probar Cami

Verifique que `COLECCION` sea `"cameloft_analytics"` en `config.py`. Antes de sincronizar, revise la [carpeta de Drive configurada](https://drive.google.com/drive/folders/1VRNhBoou34hD2Om8BIi9B04CKr95-sFM?usp=sharing). Para usar solo los archivos locales de `documentos/`, escriba `CARPETA_DRIVE=` en `.env`.

El material incluye siete documentos de Cameloft Analytics SAS sobre presentación corporativa, servicios, precios, soluciones por sector, preguntas frecuentes, proceso de trabajo y atención al cliente. El octavo archivo es la matrícula mercantil escaneada. Antes de compartirlos, verifique que tenga autorización y retire los datos personales.

```bash
python indexar.py
python preguntar.py
```

Escriba `salir` para cerrar la consola. Repita la indexación cuando cambien los documentos. Para iniciar Telegram sin guardar conversaciones, ejecute `python bot_telegram.py`.

### Activar el registro

1. Cree la base `cameloft` en PostgreSQL y ejecute [01_tabla_conversaciones.sql](sql/01_tabla_conversaciones.sql).
2. Configure `DATABASE_URL` en `.env` con sus datos de conexión. Puede usar como ejemplo local `postgresql://usuario:clave@localhost:5432/cameloft`.
3. Si el bot ya está activo, deténgalo con Ctrl+C. Inícielo con `python bot_telegram.py --registrar`.

La configuración revisada recupera cinco fragmentos y usa una distancia máxima de 0,75 para decidir si consulta al modelo. Es un valor de prueba. Para justificar el límite definitivo, complete la [comparación de las dos rondas](evaluacion/resultados.md) manteniendo iguales los demás parámetros.

</details>

**Pendientes de la entrega** — Incorporar los resultados reales de la evaluación y de las tres consultas, la justificación del límite elegido y el enlace al video.
