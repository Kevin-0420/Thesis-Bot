import speech_recognition as sr
import pyttsx3
import os
import sys

# --- 1. Test pyttsx3 (TTS / Mouth) ---
print("--- TEST 1: pyttsx3 (Text-to-Speech) ---")
try:
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 175)
    print("[Test] pyttsx3 engine initialized.")
    
    tts_engine.say("Testing Text to Speech. If you can hear this, my voice is working.")
    tts_engine.runAndWait()
    
    print("[Test] TTS test complete.")
except Exception as e:
    print(f"[Test] FATAL ERROR during TTS init: {e}")
    sys.exit(1)

# --- 2. Test PocketSphinx (STT / Ears) ---
print("\n--- TEST 2: PocketSphinx (Speech-to-Text) ---")
try:
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    print("[Test] STT Recognizer and Microphone initialized.")

    with microphone as source:
        print("[Test] Calibrating microphone for 2 seconds... Please be quiet.")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("[Test] Calibration complete.")
        
        tts_engine.say("Now, testing Speech Recognition. Please say 'hello world' after the beep.")
        tts_engine.runAndWait()
        
        print("\n[Test] Listening for 5 seconds...")
        print("\a", flush=True) # START BEEP
        
        recognizer.pause_threshold = 1.5
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        
        print("\a", flush=True) # STOP BEEP
        print("[Test] Got it! Recognizing with PocketSphinx (Offline)...")

        # --- POCKETSPHINX IMPLEMENTATION ---
        # This is much simpler. It returns a string directly.
        # It throws an UnknownValueError if it fails, which we catch below.
        text = recognizer.recognize_sphinx(audio)
        # ------------------------------------

        if text:
            print(f"[Test] PocketSphinx heard: '{text}'")
            tts_engine.say(f"Success! I heard you say: {text}")
            tts_engine.runAndWait()
        else:
            # This case is rare, usually it throws an error
            print("[Test] PocketSphinx returned empty text.")
            tts_engine.say("I heard you, but I could not understand the words.")
            tts_engine.runAndWait()

except sr.WaitTimeoutError:
    print("[Test] FAILED: Listening timed out. No speech was detected.")
    tts_engine.say("I didn't hear anything. Please check your microphone.")
    tts_engine.runAndWait()
except sr.UnknownValueError:
    print("[Test] FAILED: PocketSphinx could not understand the audio.")
    tts_engine.say("I heard you, but I could not understand the words.")
    tts_engine.runAndWait()
except Exception as e:
    print(f"[Test] FAILED: An unexpected error occurred: {e}")
    tts_engine.say("An error occurred during the speech test.")
    tts_engine.runAndWait()

print("\n--- TEST COMPLETE ---")