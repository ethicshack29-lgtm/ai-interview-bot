"""
voice.py
--------
Voice interaction module for the AI Interview Bot.
  - speak(text)   : text-to-speech via pyttsx3 (non-blocking)
  - listen()      : speech-to-text via SpeechRecognition (Google → Sphinx fallback)
  - voice_available() : detect if audio hardware is functional
Gracefully degrades to text-only mode when audio is unavailable.
"""

import threading
import queue
import logging

logger = logging.getLogger(__name__)

# ── Lazy imports so the app doesn't crash on import if libs missing ──────────
def _try_import_pyttsx3():
    try:
        import pyttsx3
        return pyttsx3
    except Exception:
        return None

def _try_import_sr():
    try:
        import speech_recognition as sr
        return sr
    except Exception:
        return None


# ── TTS: Speak ────────────────────────────────────────────────────────────────

def speak(text: str) -> bool:
    """
    Convert text to speech using pyttsx3.
    Runs in a daemon thread to avoid blocking Streamlit.

    Returns True if speech started, False if unavailable.
    """
    pyttsx3 = _try_import_pyttsx3()
    if pyttsx3 is None:
        logger.warning("pyttsx3 not available — skipping TTS")
        return False

    def _speak():
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)    # slightly slower for clarity
            engine.setProperty("volume", 0.9)
            # Choose a female voice if available
            voices = engine.getProperty("voices")
            for v in voices:
                if "female" in v.name.lower() or "zira" in v.name.lower():
                    engine.setProperty("voice", v.id)
                    break
            engine.say(text)
            engine.runAndWait()
        except Exception as exc:
            logger.error(f"TTS error: {exc}")

    t = threading.Thread(target=_speak, daemon=True)
    t.start()
    return True


# ── STT: Listen ───────────────────────────────────────────────────────────────

def listen(timeout: int = 10, phrase_time_limit: int = 30) -> dict:
    """
    Capture voice from the microphone and convert to text.

    Parameters
    ----------
    timeout          : seconds to wait for speech start
    phrase_time_limit: max seconds of recording

    Returns
    -------
    dict with keys:
        success  : bool
        text     : str  (recognised text or "")
        error    : str  (error message on failure)
        method   : str  ("google" | "sphinx" | "none")
    """
    sr = _try_import_sr()
    if sr is None:
        return {"success": False, "text": "", "error": "SpeechRecognition not installed", "method": "none"}

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except sr.WaitTimeoutError:
        return {"success": False, "text": "", "error": "No speech detected. Please try again.", "method": "none"}
    except OSError as e:
        return {"success": False, "text": "", "error": f"Microphone unavailable: {e}", "method": "none"}
    except Exception as e:
        return {"success": False, "text": "", "error": f"Audio capture error: {e}", "method": "none"}

    # Try Google STT
    try:
        text = recognizer.recognize_google(audio)
        return {"success": True, "text": text, "error": "", "method": "google"}
    except sr.UnknownValueError:
        google_err = "Could not understand audio"
    except sr.RequestError as e:
        google_err = f"Google STT unavailable: {e}"

    # Fallback: CMU Sphinx (offline)
    try:
        text = recognizer.recognize_sphinx(audio)
        return {"success": True, "text": text, "error": "", "method": "sphinx"}
    except Exception as sphinx_err:
        return {
            "success": False,
            "text": "",
            "error": f"Google: {google_err} | Sphinx: {sphinx_err}",
            "method": "none",
        }


# ── Voice availability probe ──────────────────────────────────────────────────

def voice_available() -> dict:
    """
    Probe whether TTS and STT subsystems are functional.

    Returns
    -------
    dict:
        tts : bool
        stt : bool
        message : str
    """
    tts_ok = False
    stt_ok = False
    notes = []

    # Check pyttsx3
    pyttsx3 = _try_import_pyttsx3()
    if pyttsx3:
        try:
            engine = pyttsx3.init()
            engine.stop()
            tts_ok = True
        except Exception as e:
            notes.append(f"TTS init failed: {e}")
    else:
        notes.append("pyttsx3 not installed")

    # Check SpeechRecognition + microphone
    sr = _try_import_sr()
    if sr:
        try:
            mic_list = sr.Microphone.list_microphone_names()
            stt_ok = len(mic_list) > 0
            if not stt_ok:
                notes.append("No microphone detected")
        except Exception as e:
            notes.append(f"Microphone check failed: {e}")
    else:
        notes.append("SpeechRecognition not installed")

    message = "Voice fully available" if (tts_ok and stt_ok) else " | ".join(notes) or "Unknown issue"
    return {"tts": tts_ok, "stt": stt_ok, "message": message}
