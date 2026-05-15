# ================================
# RootSaid Local AI Voice Assistant
# Brain Rehab Demo Version
# ================================

import os
import wave
import time
import uuid
import requests
import numpy as np

from datetime import datetime
from faster_whisper import WhisperModel
from piper import PiperVoice

# ==========================================
# CONFIG
# ==========================================

OLLAMA_MODEL = "gemma3:1b"

MIC_DEVICE = "plughw:3,0"

WAVE_INPUT = "/tmp/input.wav"

PIPER_MODEL = "/home/rehabpi/piper-voices/en_US-lessac-high.onnx"

BACKEND_API = "http://YOUR_BACKEND_IP:8000/api/session"

# ==========================================
# SESSION STORAGE
# ==========================================

session_id = str(uuid.uuid4())

session_start = time.time()

session_data = {
    "session_id": session_id,
    "start_time": datetime.now().isoformat(),
    "conversation": []
}

# ==========================================
# LOAD WHISPER
# ==========================================

print("⏳ Loading speech recognition model...")

whisper_model = WhisperModel(
    "tiny",
    compute_type="int8"
)

print("✅ Speech recognition ready!")

# ==========================================
# LOAD PIPER
# ==========================================

print("⏳ Loading text-to-speech model...")

piper_voice = PiperVoice.load(PIPER_MODEL)

print("✅ Text-to-speech ready!")

# ==========================================
# STARTUP
# ==========================================

print("\n=== RootSaid Local AI Voice Assistant ===")
print(f"Model : {OLLAMA_MODEL}")
print("Voice : Piper Lessac High")
print(f"Mic   : {MIC_DEVICE}")
print("==========================================")

# ==========================================
# SPEAK FUNCTION
# ==========================================

def speak(text):

    print(f"\n🤖 AI: {text}")

    output_file = "/tmp/output.wav"

    with wave.open(output_file, "wb") as wf:

        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)

        for chunk in piper_voice.synthesize(text):

            audio_int16 = (
                chunk.audio_float_array * 32767
            ).astype(np.int16)

            wf.writeframes(audio_int16.tobytes())

    os.system(f"aplay {output_file}")

# ==========================================
# TRANSCRIBE FUNCTION
# ==========================================

def transcribe():

    print("🎤 Listening... speak now")

    command = (
        f"arecord "
        f"-D {MIC_DEVICE} "
        f"-f S16_LE "
        f"-r 16000 "
        f"-c 1 "
        f"-d 5 "
        f"{WAVE_INPUT}"
    )

    os.system(command)

    print("✅ Recording done")

    if not os.path.exists(WAVE_INPUT):

        print("❌ Audio file missing")

        return ""

    print("🧠 Transcribing...")

    segments, _ = whisper_model.transcribe(
        WAVE_INPUT,
        language="en"
    )

    text = ""

    for segment in segments:

        text += segment.text

    return text.strip()

# ==========================================
# ASK OLLAMA
# ==========================================

def ask_llm(question):

    system_prompt = """
You are a calm brain rehabilitation assistant.

Give short responses.

Focus on:
- memory exercises
- attention exercises
- encouragement

Keep responses under 2 sentences.
"""

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False
    }

    response = requests.post(
        "http://localhost:11434/api/chat",
        json=payload
    )

    data = response.json()

    return data["message"]["content"]

# ==========================================
# SEND SESSION TO BACKEND
# ==========================================

def send_session_to_backend():

    session_data["end_time"] = datetime.now().isoformat()

    session_data["duration"] = int(
        time.time() - session_start
    )

    session_data["total_questions"] = len(
        session_data["conversation"]
    )

    session_data["device"] = "Raspberry Pi 4"

    session_data["mode"] = "brain_rehab"

    try:

        response = requests.post(
            BACKEND_API,
            json=session_data,
            timeout=10
        )

        print(
            f"\n✅ Session uploaded: {response.status_code}"
        )

    except Exception as e:

        print(f"\n❌ Backend error: {e}")

# ==========================================
# MAIN LOOP
# ==========================================

speak(
    "Welcome. Brain rehabilitation assistant is ready."
)

try:

    while True:

        input(
            "\nPress Enter to speak "
            "(Ctrl+C to quit)..."
        )

        question = transcribe()

        if not question:

            continue

        print(f"\n🧑 You: {question}")

        answer = ask_llm(question)

        print(f"\n🤖 AI: {answer}")

        # STORE CONVERSATION

        session_data["conversation"].append({

            "user": question,

            "assistant": answer,

            "timestamp": datetime.now().isoformat()
        })

        speak(answer)

except KeyboardInterrupt:

    print("\n🛑 Ending rehab session...")

    send_session_to_backend()

    print("\n👋 Goodbye!")
