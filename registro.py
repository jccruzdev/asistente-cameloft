"""Guardar las conversaciones de Cami en PostgreSQL.

El bot llama a verificar() al iniciar con --registrar y a guardar() después
de responder cada pregunta de una persona que aceptó el registro.

Prueba:  python bot_telegram.py --registrar
"""
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()


def verificar():
    """Comprueba la conexión y la tabla antes de iniciar el bot."""
    if not DATABASE_URL:
        raise SystemExit("Falta DATABASE_URL en el archivo .env (ver README).")
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=8) as conexion:
            conexion.execute("SELECT 1 FROM conversaciones LIMIT 0")
    except psycopg.errors.UndefinedTable:
        raise SystemExit("Falta la tabla conversaciones. Ejecute sql/01_tabla_conversaciones.sql.") from None
    except psycopg.Error:
        raise SystemExit("Revise DATABASE_URL, el servicio PostgreSQL y los permisos de conexión y lectura.") from None


def guardar(persona, pregunta, respuesta, fuentes, distancia, segundos):
    """Guarda una consulta con el código de la persona que entrega el bot."""
    documentos = []
    for fuente in fuentes:                       # un documento puede aparecer en varias páginas
        if fuente["documento"] not in documentos:
            documentos.append(fuente["documento"])
    respondida = bool(documentos)                # si Cami rechaza la pregunta, no cita fuentes

    # PostgreSQL asigna la fecha y la hora al insertar la fila.
    with psycopg.connect(DATABASE_URL, connect_timeout=8) as conexion:
        conexion.execute("""
            INSERT INTO conversaciones
                (persona, pregunta, respuesta, documentos, distancia, respondida, segundos)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (persona, pregunta, respuesta, documentos, distancia, respondida, segundos))
