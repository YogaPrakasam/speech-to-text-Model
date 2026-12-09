# import os
# import io
# import wave
# import sqlite3
# import asyncio

# from pathlib import Path
# from datetime import datetime
# from typing import List

# from fastapi import FastAPI, WebSocket, WebSocketDisconnect
# from fastapi.responses import FileResponse
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel
# from faster_whisper import WhisperModel


# # --------------------------------------------------
# # CONFIGURATION
# # --------------------------------------------------

# BASE_DIR = Path(__file__).resolve().parent.parent
# DB_PATH = BASE_DIR / "transcriptions.db"
# STATIC_DIR = BASE_DIR / "app" / "static"

# # High-accuracy Whisper model.
# MODEL_SIZE = os.getenv("WHISPER_MODEL", "large-v3")

# SAMPLE_RATE = 16000
# SAMPLE_WIDTH = 2
# CHANNELS = 1

# # Audio chunk duration for live transcription.
# CHUNK_DURATION = 8
# CHUNK_SIZE = SAMPLE_RATE * SAMPLE_WIDTH * CHUNK_DURATION


# # --------------------------------------------------
# # LANGUAGE NAMES
# # --------------------------------------------------

# LANGUAGE_NAMES = {
#     "en": "English",
#     "hi": "Hindi",
#     "ta": "Tamil",
#     "te": "Telugu",
#     "kn": "Kannada",
#     "ml": "Malayalam",
#     "bn": "Bengali",
#     "gu": "Gujarati",
#     "mr": "Marathi",
#     "pa": "Punjabi",
#     "ur": "Urdu",
#     "as": "Assamese",
#     "ne": "Nepali",
#     "sa": "Sanskrit",
#     "or": "Odia",
#     "es": "Spanish",
#     "fr": "French",
#     "de": "German",
#     "it": "Italian",
#     "pt": "Portuguese",
#     "ru": "Russian",
#     "ja": "Japanese",
#     "ko": "Korean",
#     "zh": "Chinese",
#     "ar": "Arabic",
#     "tr": "Turkish",
#     "nl": "Dutch",
#     "pl": "Polish",
#     "uk": "Ukrainian",
#     "id": "Indonesian",
#     "th": "Thai",
#     "vi": "Vietnamese",
#     "sv": "Swedish",
#     "da": "Danish",
#     "fi": "Finnish",
#     "el": "Greek",
#     "he": "Hebrew",
#     "fa": "Persian",
#     "ro": "Romanian",
#     "hu": "Hungarian",
#     "cs": "Czech",
#     "sk": "Slovak",
#     "bg": "Bulgarian",
#     "hr": "Croatian",
#     "sr": "Serbian",
#     "ms": "Malay",
#     "sw": "Swahili",
#     "unknown": "Unknown"
# }


# def get_language_name(code):

#     if not code:
#         return "Unknown"

#     return LANGUAGE_NAMES.get(
#         code.lower(),
#         code.upper()
#     )


# # --------------------------------------------------
# # LOAD WHISPER MODEL
# # --------------------------------------------------

# print(f"Loading Whisper {MODEL_SIZE} model...")

# model = WhisperModel(
#     MODEL_SIZE,
#     device="cpu",
#     compute_type="int8"
# )

# print("Whisper model loaded successfully.")


# # --------------------------------------------------
# # DATABASE
# # --------------------------------------------------

# def get_connection():

#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row

#     return conn


# def initialize_database():

#     with get_connection() as conn:

#         conn.execute("""
#             CREATE TABLE IF NOT EXISTS transcriptions (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 text TEXT NOT NULL,
#                 language TEXT,
#                 created_at TEXT NOT NULL
#             )
#         """)

#         conn.commit()


# initialize_database()


# def save_transcription(text, language):

#     if not text or not text.strip():
#         return

#     created_at = datetime.now().astimezone().isoformat(
#         timespec="seconds"
#     )

#     with get_connection() as conn:

#         conn.execute(
#             """
#             INSERT INTO transcriptions
#             (text, language, created_at)
#             VALUES (?, ?, ?)
#             """,
#             (text.strip(), language, created_at)
#         )

#         conn.commit()


# # --------------------------------------------------
# # FASTAPI APPLICATION
# # --------------------------------------------------

# app = FastAPI(title="Real-Time Speech to Text")

# app.mount(
#     "/static",
#     StaticFiles(directory=str(STATIC_DIR)),
#     name="static"
# )


# @app.get("/")
# async def home():

#     return FileResponse(STATIC_DIR / "index.html")


# # --------------------------------------------------
# # CONVERT PCM AUDIO TO WAV
# # --------------------------------------------------

# def convert_pcm_to_wav(pcm_data):

#     wav_buffer = io.BytesIO()

#     with wave.open(wav_buffer, "wb") as wav_file:

#         wav_file.setnchannels(CHANNELS)
#         wav_file.setsampwidth(SAMPLE_WIDTH)
#         wav_file.setframerate(SAMPLE_RATE)

#         wav_file.writeframes(pcm_data)

#     wav_buffer.seek(0)

#     return wav_buffer


# # --------------------------------------------------
# # HIGH-ACCURACY TRANSCRIPTION
# # --------------------------------------------------

# def transcribe_pcm(pcm_data):

#     if not pcm_data:
#         return "", "Unknown"

#     wav_buffer = convert_pcm_to_wav(pcm_data)

#     segments, info = model.transcribe(

#         wav_buffer,

#         language=None,

#         task="transcribe",

#         # More decoding search for better recognition.
#         beam_size=5,

#         patience=1.5,

#         # Improve recognition consistency.
#         temperature=0,

#         condition_on_previous_text=True,

#         # Avoid translating speech into another language.
#         vad_filter=True,

#         vad_parameters={
#             "min_silence_duration_ms": 500,
#             "speech_pad_ms": 400
#         },

#         # Reduce incorrect hallucinated speech.
#         no_speech_threshold=0.6,

#         compression_ratio_threshold=2.4,

#         log_prob_threshold=-1.0

#     )

#     text = " ".join(
#         segment.text.strip()
#         for segment in segments
#         if segment.text.strip()
#     )

#     language = get_language_name(info.language)

#     return text.strip(), language


# # --------------------------------------------------
# # HISTORY API
# # --------------------------------------------------

# @app.get("/api/transcriptions")
# async def get_transcriptions():

#     with get_connection() as conn:

#         rows = conn.execute("""
#             SELECT id, text, language, created_at
#             FROM transcriptions
#             ORDER BY id DESC
#         """).fetchall()

#     return [dict(row) for row in rows]


# class UpdateTranscription(BaseModel):
#     text: str


# @app.put("/api/transcriptions/{item_id}")
# async def update_transcription(
#     item_id: int,
#     request: UpdateTranscription
# ):

#     with get_connection() as conn:

#         cursor = conn.execute(
#             """
#             UPDATE transcriptions
#             SET text = ?
#             WHERE id = ?
#             """,
#             (request.text.strip(), item_id)
#         )

#         conn.commit()

#     return {"success": cursor.rowcount > 0}


# class BulkDeleteRequest(BaseModel):
#     ids: List[int]


# @app.delete("/api/transcriptions/bulk")
# async def bulk_delete_transcriptions(request: BulkDeleteRequest):

#     if not request.ids:
#         return {"success": True, "deleted": 0}

#     placeholders = ",".join("?" for _ in request.ids)

#     with get_connection() as conn:

#         cursor = conn.execute(
#             f"DELETE FROM transcriptions WHERE id IN ({placeholders})",
#             request.ids
#         )

#         conn.commit()

#     return {
#         "success": True,
#         "deleted": cursor.rowcount
#     }


# @app.delete("/api/transcriptions/{item_id}")
# async def delete_transcription(item_id: int):

#     with get_connection() as conn:

#         cursor = conn.execute(
#             "DELETE FROM transcriptions WHERE id = ?",
#             (item_id,)
#         )

#         conn.commit()

#     return {"success": cursor.rowcount > 0}


# # --------------------------------------------------
# # WEBSOCKET TRANSCRIPTION
# # --------------------------------------------------

# @app.websocket("/ws/transcribe")
# async def websocket_transcribe(websocket: WebSocket):

#     await websocket.accept()

#     audio_buffer = bytearray()

#     # Store the complete original recording.
#     full_recording = bytearray()

#     # Store live transcription results.
#     transcript_parts = []

#     detected_language = "Unknown"

#     transcription_saved = False

#     # ----------------------------------------------
#     # LIVE TRANSCRIPTION
#     # ----------------------------------------------

#     async def process_audio(pcm_data):

#         nonlocal detected_language

#         if not pcm_data:
#             return

#         await websocket.send_json({
#             "type": "processing"
#         })

#         text, language = await asyncio.to_thread(
#             transcribe_pcm,
#             pcm_data
#         )

#         if text.strip():

#             transcript_parts.append(text.strip())

#             detected_language = language

#             complete_preview = " ".join(transcript_parts)

#             await websocket.send_json({
#                 "type": "partial",
#                 "text": complete_preview,
#                 "language": detected_language
#             })

#     # ----------------------------------------------
#     # FINAL FULL-RECORDING TRANSCRIPTION
#     # ----------------------------------------------

#     async def finalize_transcription():

#         nonlocal transcription_saved
#         nonlocal detected_language

#         if transcription_saved:
#             return

#         if not full_recording:

#             await websocket.send_json({
#                 "type": "final",
#                 "text": "",
#                 "language": "Unknown"
#             })

#             return

#         await websocket.send_json({
#             "type": "processing"
#         })

#         # Re-transcribe the entire recording.
#         # This gives Whisper more context than isolated chunks.

#         final_text, final_language = await asyncio.to_thread(
#             transcribe_pcm,
#             bytes(full_recording)
#         )

#         if final_text.strip():

#             detected_language = final_language

#             save_transcription(
#                 final_text,
#                 detected_language
#             )

#             transcription_saved = True

#             await websocket.send_json({
#                 "type": "final",
#                 "text": final_text,
#                 "language": detected_language
#             })

#         else:

#             await websocket.send_json({
#                 "type": "final",
#                 "text": "",
#                 "language": "Unknown"
#             })

#     # ----------------------------------------------
#     # RECEIVE AUDIO
#     # ----------------------------------------------

#     try:

#         while True:

#             message = await websocket.receive()

#             # --------------------------------------
#             # STOP RECORDING
#             # --------------------------------------

#             if message.get("text") == "STOP":

#                 # Process remaining audio for live display.
#                 if audio_buffer:

#                     await process_audio(
#                         bytes(audio_buffer)
#                     )

#                     audio_buffer.clear()

#                 # Generate the final full-recording transcript.
#                 await finalize_transcription()

#                 await websocket.send_json({
#                     "type": "done"
#                 })

#                 break

#             # --------------------------------------
#             # RECEIVE AUDIO DATA
#             # --------------------------------------

#             audio_data = message.get("bytes")

#             if audio_data:

#                 # Preserve complete original recording.
#                 full_recording.extend(audio_data)

#                 audio_buffer.extend(audio_data)

#                 # Process audio in chunks for live updates.
#                 while len(audio_buffer) >= CHUNK_SIZE:

#                     chunk = bytes(
#                         audio_buffer[:CHUNK_SIZE]
#                     )

#                     del audio_buffer[:CHUNK_SIZE]

#                     await process_audio(chunk)

#     except WebSocketDisconnect:

#         print("Recording disconnected unexpectedly.")

#         try:

#             if audio_buffer:

#                 await process_audio(
#                     bytes(audio_buffer)
#                 )

#                 audio_buffer.clear()

#             await finalize_transcription()

#         except Exception as error:

#             print("Final transcription error:", error)

#     except Exception as error:

#         print("WebSocket error:", error)

#         try:

#             await websocket.send_json({
#                 "type": "error",
#                 "message": "Transcription failed. Please try again."
#             })

#         except Exception:
#             pass

#     finally:

#         print("Recording session ended.")


































import os
import io
import wave
import sqlite3
import asyncio

from pathlib import Path
from datetime import datetime
from typing import List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from groq import Groq


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "transcriptions.db"
STATIC_DIR = BASE_DIR / "app" / "static"

MODEL_NAME = "whisper-large-v3-turbo"

SAMPLE_RATE = 16000
SAMPLE_WIDTH = 2
CHANNELS = 1

MAX_AUDIO_SIZE = 20 * 1024 * 1024


# --------------------------------------------------
# GROQ CLIENT
# --------------------------------------------------

def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY environment variable is missing.")

    return Groq(api_key=api_key)


# --------------------------------------------------
# LANGUAGE NAMES
# --------------------------------------------------

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "bn": "Bengali",
    "gu": "Gujarati",
    "mr": "Marathi",
    "pa": "Punjabi",
    "ur": "Urdu",
    "as": "Assamese",
    "ne": "Nepali",
    "sa": "Sanskrit",
    "or": "Odia",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese",
    "ar": "Arabic",
    "tr": "Turkish",
    "nl": "Dutch",
    "pl": "Polish",
    "uk": "Ukrainian",
    "id": "Indonesian",
    "th": "Thai",
    "vi": "Vietnamese",
    "sv": "Swedish",
    "da": "Danish",
    "fi": "Finnish",
    "el": "Greek",
    "he": "Hebrew",
    "fa": "Persian",
    "ro": "Romanian",
    "hu": "Hungarian",
    "cs": "Czech",
    "sk": "Slovak",
    "bg": "Bulgarian",
    "hr": "Croatian",
    "sr": "Serbian",
    "ms": "Malay",
    "sw": "Swahili",
    "unknown": "Unknown"
}


def get_language_name(language):
    if not language:
        return "Unknown"

    language = language.strip().lower()

    if language in LANGUAGE_NAMES:
        return LANGUAGE_NAMES[language]

    for code, name in LANGUAGE_NAMES.items():
        if name.lower() == language:
            return name

    return language.capitalize()


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transcriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                language TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


initialize_database()


def save_transcription(text, language):
    if not text or not text.strip():
        return

    created_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO transcriptions
            (text, language, created_at)
            VALUES (?, ?, ?)
            """,
            (text.strip(), language, created_at)
        )
        conn.commit()


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(title="Multilingual Speech to Text")

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")


# --------------------------------------------------
# CONVERT PCM AUDIO TO WAV
# --------------------------------------------------

def convert_pcm_to_wav(pcm_data):

    wav_buffer = io.BytesIO()

    with wave.open(wav_buffer, "wb") as wav_file:
        wav_file.setnchannels(CHANNELS)
        wav_file.setsampwidth(SAMPLE_WIDTH)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm_data)

    wav_buffer.seek(0)

    return wav_buffer


# --------------------------------------------------
# GROQ SPEECH-TO-TEXT TRANSCRIPTION
# --------------------------------------------------

def transcribe_pcm(pcm_data):

    if not pcm_data:
        return "", "Unknown"

    wav_buffer = convert_pcm_to_wav(pcm_data)

    client = get_groq_client()

    result = client.audio.transcriptions.create(
        file=("recording.wav", wav_buffer, "audio/wav"),
        model=MODEL_NAME,
        response_format="verbose_json",
        temperature=0
    )

    text = result.text.strip()

    language = get_language_name(
        getattr(result, "language", None)
    )

    return text, language


# --------------------------------------------------
# HISTORY API
# --------------------------------------------------

@app.get("/api/transcriptions")
async def get_transcriptions():

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, text, language, created_at
            FROM transcriptions
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


class UpdateTranscription(BaseModel):
    text: str


@app.put("/api/transcriptions/{item_id}")
async def update_transcription(
    item_id: int,
    request: UpdateTranscription
):

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE transcriptions
            SET text = ?
            WHERE id = ?
            """,
            (request.text.strip(), item_id)
        )

        conn.commit()

    return {"success": cursor.rowcount > 0}


class BulkDeleteRequest(BaseModel):
    ids: List[int]


@app.delete("/api/transcriptions/bulk")
async def bulk_delete_transcriptions(request: BulkDeleteRequest):

    if not request.ids:
        return {"success": True, "deleted": 0}

    placeholders = ",".join("?" for _ in request.ids)

    with get_connection() as conn:
        cursor = conn.execute(
            f"DELETE FROM transcriptions WHERE id IN ({placeholders})",
            request.ids
        )

        conn.commit()

    return {
        "success": True,
        "deleted": cursor.rowcount
    }


@app.delete("/api/transcriptions/{item_id}")
async def delete_transcription(item_id: int):

    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM transcriptions WHERE id = ?",
            (item_id,)
        )

        conn.commit()

    return {"success": cursor.rowcount > 0}


# --------------------------------------------------
# WEBSOCKET TRANSCRIPTION
# --------------------------------------------------

@app.websocket("/ws/transcribe")
async def websocket_transcribe(websocket: WebSocket):

    await websocket.accept()

    full_recording = bytearray()

    async def finalize_transcription():

        if not full_recording:
            await websocket.send_json({
                "type": "final",
                "text": "",
                "language": "Unknown"
            })
            return

        if len(full_recording) > MAX_AUDIO_SIZE:
            await websocket.send_json({
                "type": "error",
                "message": "Recording is too large. Please record a shorter audio clip."
            })
            return

        await websocket.send_json({
            "type": "processing"
        })

        try:
            final_text, final_language = await asyncio.to_thread(
                transcribe_pcm,
                bytes(full_recording)
            )

            if final_text:
                save_transcription(final_text, final_language)

            await websocket.send_json({
                "type": "final",
                "text": final_text,
                "language": final_language
            })

        except Exception as error:
            print("Groq transcription error:", error)

            await websocket.send_json({
                "type": "error",
                "message": "Transcription failed. Please try again."
            })

    try:

        while True:

            message = await websocket.receive()

            if message.get("text") == "STOP":

                await finalize_transcription()

                await websocket.send_json({
                    "type": "done"
                })

                break

            audio_data = message.get("bytes")

            if audio_data:

                full_recording.extend(audio_data)

                if len(full_recording) > MAX_AUDIO_SIZE:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Recording is too large."
                    })
                    break

    except WebSocketDisconnect:
        print("Recording disconnected unexpectedly.")

    except Exception as error:
        print("WebSocket error:", error)

    finally:
        print("Recording session ended.")