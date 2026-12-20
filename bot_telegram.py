"""Paso 6. El canal: un bot de Telegram que usa el núcleo RAG.

Antes de correrlo:
  1. En Telegram, abra un chat con @BotFather, envíe /newbot y siga las instrucciones.
  2. Copie el token que le entrega y péguelo en el archivo .env  (TELEGRAM_TOKEN=...).
  3. Cargue la base vectorial:  python indexar.py
Luego:
    python bot_telegram.py
El bot responde mientras este programa esté abierto (Ctrl+C lo detiene).
"""
import argparse
import asyncio
import hmac
import re
import time
import unicodedata
from uuid import UUID

from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from config import TELEGRAM_TOKEN
from rag.responder import responder

BIENVENIDA = ("¡Hola! Soy Cami, el asistente virtual de Cameloft Analytics.\n\n"
              "Pregúnteme por nuestros servicios, precios de referencia "
              "o el diagnóstico inicial. Escriba su pregunta o toque un botón.")

BOTON_SALIR = "🚪 Salir"
BOTONES = ReplyKeyboardMarkup([
    ["¿Qué servicios ofrecen?", "¿Cuánto cuesta el diagnóstico inicial?"],
    ["¿Qué incluye Tablero Express?"],
    ["¿Qué incluye el piloto IoT de 90 días?"],
    [BOTON_SALIR],
], resize_keyboard=True)

# Palabras de cortesía. Un mensaje que solo tiene estas no es una pregunta.
CORTESIA = set("hola holi hey saludos buenas buenos buen dia dias tarde tardes noche noches "
               "que tal como estas esta usted muy bien cami ok vale listo perfecto genial "
               "gracias muchas mil amable chao adios hasta luego pronto".split())


def contestar_cortesia(texto):
    """Contesta un saludo, un gracias o una despedida. Si es una pregunta, devuelve None."""
    texto = unicodedata.normalize("NFD", texto.lower())   # separa las tildes de las letras
    texto = texto.encode("ascii", "ignore").decode()      # y las quita: "días" queda "dias"
    palabras = set(re.findall(r"[a-z]+", texto))          # deja solo las palabras
    if palabras - CORTESIA:                               # sobra alguna palabra: es una pregunta
        return None
    if "gracias" in palabras:
        return "¡Con gusto! 😊 Si tiene otra pregunta, aquí estoy."
    if palabras & {"chao", "adios", "luego"}:
        return "¡Hasta pronto! Gracias por escribir a Cameloft Analytics."
    return BIENVENIDA


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde al comando /start con la bienvenida y los botones."""
    texto = BIENVENIDA
    if context.bot_data["registrar"] and not context.user_data.get("avisado"):
        texto += ("\n\nGuardamos esta conversación para mejorar la atención. "
                  "Por favor, no comparta datos personales.")
    await update.message.reply_text(texto, reply_markup=BOTONES)
    context.user_data["avisado"] = True


async def salir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["avisado"] = False  # sesión cerrada hasta que se envíe /start
    await update.message.reply_text(
        "¡Gracias por escribir a Cameloft Analytics! Para volver a conversar, escriba /start.",
        reply_markup=ReplyKeyboardRemove())


async def mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde cualquier mensaje de texto: la cortesía directo y las preguntas con el RAG."""
    registrar = context.bot_data["registrar"]
    if update.message.text.strip() == BOTON_SALIR:
        await salir(update, context)
        return
    if context.user_data.get("avisado") is False:
        await update.message.reply_text("Para volver a conversar, escriba /start.")
        return
    pregunta = update.message.text
    saludo = contestar_cortesia(pregunta)
    if registrar and "avisado" not in context.user_data:
        await inicio(update, context)  # también si la primera pregunta llega sin /start
        if saludo == BIENVENIDA:
            return
    if saludo:                                                          # un saludo no se busca en los documentos
        await update.message.reply_text(saludo, reply_markup=BOTONES)
        return
    await update.message.chat.send_action(ChatAction.TYPING)           # muestra "escribiendo..."
    inicio_consulta = time.perf_counter()
    resultado = await asyncio.to_thread(responder, pregunta)  # el RAG corre sin bloquear el bot
    segundos = time.perf_counter() - inicio_consulta
    respuesta, fuentes = resultado[:2]
    if len(resultado) == 2:  # formato del responder.py original
        distancia = None
        fuentes = [{"documento": f.split(" (")[0], "ubicacion": f.partition(" (")[2].removesuffix(")")}
                   for f in fuentes]
    else:
        distancia = resultado[2]

    texto = respuesta
    for fuente in fuentes:
        texto += f"\n\n📄 Fuente: {fuente['documento']}"
        if fuente["ubicacion"]:
            texto += f" ({fuente['ubicacion'].removesuffix(' (OCR)')})"
    await update.message.reply_text(texto, reply_markup=BOTONES)

    if registrar:
        from registro import guardar
        # Código estable por persona sin guardar su identificador de Telegram.
        clave = hmac.digest(TELEGRAM_TOKEN.encode(), f"cameloft:{update.effective_user.id}".encode(), "sha256")
        persona = UUID(bytes=clave[:16], version=4)
        try:
            await asyncio.to_thread(guardar, persona, pregunta, respuesta, fuentes, distancia, segundos)
        except Exception as error:
            print("Error de registro:", type(error).__name__)
            await update.message.reply_text("No se pudo guardar la consulta.")


def main():
    if not TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_TOKEN en el archivo .env (ver README).")
    parser = argparse.ArgumentParser()
    parser.add_argument("--registrar", action="store_true", help="Guardar las consultas en PostgreSQL")
    registrar = parser.parse_args().registrar
    if registrar:
        from registro import verificar
        verificar()
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.bot_data["registrar"] = registrar
    app.add_handler(CommandHandler("salir", salir, filters=filters.ChatType.PRIVATE))
    app.add_handler(CommandHandler("start", inicio, filters=filters.ChatType.PRIVATE))                          # /start
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND, mensaje))  # todo lo demás
    print("Cami está en línea en Telegram. Ctrl+C para detenerlo.")
    app.run_polling()                                                          # pregunta a Telegram si hay mensajes nuevos


if __name__ == "__main__":
    main()
