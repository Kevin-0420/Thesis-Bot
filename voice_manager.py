import speech_recognition as sr
import pyttsx3  # <--- Using pyttsx3 (offline)
import os
import time

# --- 1. "Mouth" - Text-to-Speech (TTS) Setup ---
try:
    tts_engine = pyttsx3.init()
    print("[Voice Log] pyttsx3 Engine Initialized (Offline).")
    
    # --- ADJUST SPEED HERE ---
    tts_engine.setProperty('rate', 175) 

except Exception as e:
    print(f"[Voice Log] ERROR: Failed to initialize TTS engine: {e}")
    tts_engine = None

def speak(text):
    """
    This is the pyttsx3 speak function.
    It's fast and works offline.
    """
    if tts_engine:
        print(f"[Voice Log] Speaking: {text}")
        tts_engine.say(text)
        tts_engine.runAndWait()
    else:
        print(f"[Voice Log] (TTS DISABLED): {text}")

# --- 2. "Ears" - Speech-to-Text (STT) Setup ---
try:
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    print("[Voice Log] STT Recognizer and Microphone Initialized.")
except Exception as e:
    print(f"FATAL ERROR: Failed to initialize SpeechRecognition: {e}")

# --- 3. Calibration (Very Important!) ---
def calibrate_microphone():
    print("\n[Voice Log] Calibrating microphone for ambient noise...")
    print("Please be quiet for 2 seconds.")
    try:
        if not isinstance(microphone, sr.Microphone):
            print("[Voice Log] Microphone not initialized, skipping calibration.")
            return
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Calibration complete.")
    except Exception as e:
        print(f"[Voice Log] ERROR during microphone calibration: {e}")

# --- 4. Standard Listening Function (MODIFIED FOR GOOGLE STT) ---
def listen_for_command(is_long_listen=False):
    """
    Listens actively for a user's command using GOOGLE STT (online).
    - is_long_listen=False (default): 5-second listen (for auth, modality, yes/no)
    - is_long_listen=True: 8-second listen (for user queries)
    """
    if not isinstance(microphone, sr.Microphone):
         print("[Voice Log] Microphone not initialized properly.")
         return "__UNKNOWN__"

    with microphone as source:
        print("\nListening... (Speak your command)")
        
        # --- Play "start" beep ---
        print("\a", flush=True) 
        
        try:
            if is_long_listen:
                # --- LONG LISTEN MODE (for queries) ---
                print("[Debug] Using LONG listen mode (8s limit, 3s pause)")
                recognizer.pause_threshold = 3.0 # Stops after 3s of silence
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=8) 
            else:
                # --- SHORT LISTEN MODE (for commands) ---
                print("[Debug] Using SHORT listen mode (5s limit, 1.5s pause)")
                recognizer.pause_threshold = 1.5 # Shorter pause for short commands
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

            # --- Play "stop" beep ---
            print("\a", flush=True) 
            
            print("Got it! Recognizing (Online with Google)...")
            
            # --- GOOGLE STT IMPLEMENTATION ---
            text = recognizer.recognize_google(audio)
            # ---------------------------------

            print(f"[Voice Log] Heard: {text}")
            return text.lower()

        except sr.WaitTimeoutError:
            print("[Voice Log] Listening timed out. No speech detected.")
            print("\a", flush=True) # Play "stop" beep on failure
            return None
        except sr.UnknownValueError:
            print("[Voice Log] Google STT could not understand audio. Try speaking clearer.")
            print("\a", flush=True) # Play "stop" beep on failure
            return "__UNKNOWN__"
        except sr.RequestError as e:
            print(f"[Voice Log] Google STT network or API error: {e}")
            print("\a", flush=True) # Play "stop" beep on failure
            return "__UNKNOWN__"
        except Exception as e:
            print(f"[Voice Log] An unknown microphone or recognition error occurred: {e}")
            print("\a", flush=True) # Play "stop" beep on failure
            return "__UNKNOWN__"

# --- 5. Silent Wake-Word Listener (MODIFIED FOR GOOGLE STT) ---
def listen_silently():
    """
    Listens passively for the wake word using GOOGLE STT (online).
    """
    if not isinstance(microphone, sr.Microphone):
         print("[Voice Log] Microphone not initialized properly for silent listening.")
         return ""

    with microphone as source:
        recognizer.pause_threshold = 1.5
        try:
            # Wake word listen is always short (5 seconds)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5) 
            
            # --- GOOGLE STT IMPLEMENTATION ---
            text = recognizer.recognize_google(audio)
            # ---------------------------------
            
            print(f"[Voice Log] Silently heard: {text}")
            return text.lower()
        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError, Exception):
            # Ignore all errors/timeouts silently
            pass
            
    return ""