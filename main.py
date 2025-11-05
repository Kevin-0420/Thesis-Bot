import threading
import time
import sys
import random # Import the random module

# --- 1. Import All Our Project Pieces ---
try:
    from app import app
    from logic_controller import get_smart_response
    # Ensure using the voice_manager with None/__UNKNOWN__ returns
    from voice_manager import speak, listen_for_command, calibrate_microphone, listen_silently
except ImportError as e:
    print(f"FATAL ERROR: Failed to import a required module: {e}")
    print("Please ensure all files (app.py, logic_controller.py, voice_manager.py) are in the same directory.")
    sys.exit(1)
except Exception as e:
    print(f"FATAL ERROR during imports: {e}") # Catch other potential import errors
    sys.exit(1)


# --- 2. Setup the Web Server Thread ---
def start_web_server():
    """
    Starts the Flask web server in a background thread.
    """
    print("[Main] Starting Flask web server on http://0.0.0.0:5000")
    try:
        # Run with debug and reloader off to prevent conflicts
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
    except Exception as e:
        print(f"[Main-Web Error] Web server failed to start: {e}")
        print("Web chat will be unavailable.")


# --- 3. The Voice Mode Sub-Loop (With Revised Post-Query & Query Timeout Flow) ---
# (This function remains unchanged from your provided code)
def run_voice_mode(user_name, user_role, first_command=None):
    """
    Handles voice interaction loop.
    Implements 2-strike failure (any type) for sleep mode.
    Revised post-query prompt.
    """
    speak("I am now in voice mode.")

    command = first_command
    fail_count = 0 # Single counter for any failure in this mode

    while True: # Main query loop
        try:
            # --- 1. Process command OR Listen for command ---
            if command is None: # Need to listen first
                print(f"\n[Voice Kiosk] Listening for query from {user_name}...")
                command = listen_for_command(is_long_listen=True) # Use long listen for query

            # --- 2. Handle Listening Outcome ---
            if command is None or command == "__UNKNOWN__":
                fail_count += 1
                print(f"[Logic] Voice Mode Query Failure ({fail_count}/2).")
                if fail_count >= 2:
                    speak("I'm having trouble understanding or hearing you. Going back to sleep now.")
                    return # Exit voice loop -> Sleep
                speak("Sorry, I did not understand that or I didn’t hear your voice clearly.")
                speak("Please state your query again.") # Ask again clearly
                command = None # Force listen again next loop
                continue # Go back to start of loop to re-listen

            # --- 3. Process Valid Command ---
            # If we reach here, command is valid text, reset fail count
            fail_count = 0

            if "satisfied" in command:
                speak(f"Okay, goodbye {user_name}. I'm happy to serve you. Logging you out and going back to sleep.")
                return # Exit voice loop -> Sleep

            # Process the normal query
            print(f"[Voice Kiosk] Heard command: '{command}'")
            response = get_smart_response(command, user_name)
            if response:
                print(f"[Voice Kiosk] Speaking response: '{response}'")
                speak(response)
            else:
                speak("I'm sorry, I couldn't find an answer for that.")

            # --- Post-Query Follow-Up ---
            follow_up_fail_count = 0
            while True: # Loop asking for follow-up
                # Revised Prompt
                speak("Do you still have any queries? If none, just say 'satisfied' and I'll log out your user identity, or else say 'continue'.")
                follow_up_response = listen_for_command(is_long_listen=False) # Use short listen for yes/no

                if follow_up_response is None or follow_up_response == "__UNKNOWN__":
                    follow_up_fail_count += 1
                    print(f"[Logic] Post-query Failure ({follow_up_fail_count}/2).")
                    if follow_up_fail_count >= 2:
                        speak("I'm having trouble understanding your response. Logging out and going back to sleep.")
                        return # Exit voice loop -> Sleep
                    speak("Sorry, I did not understand that or I didn’t hear your voice clearly.")
                    continue # Re-ask follow-up

                # Reset fail count if response was valid
                follow_up_fail_count = 0

                if "satisfied" in follow_up_response:
                    speak(f"Okay, goodbye {user_name}. I'm happy to serve you. Logging you out and going back to sleep.")
                    return # Exit voice loop -> Sleep
                if "continue" in follow_up_response:
                    speak("Okay, what is your next question?")
                    command = None # Clear command so we listen next
                    break # Exit follow-up loop, continue outer query loop to listen
                # Heard something else - treat as error, re-ask follow-up
                speak("Sorry, I need 'satisfied' or 'continue'. Let's try again.")
                continue # Re-ask follow-up
            # --- End Post-Query Follow-Up ---

        except Exception as e:
            print(f"[Voice Mode Error] An unexpected error occurred: {e}")
            speak("I'm sorry, I've run into an unexpected error. Let's try asking again.")
            command = None # Reset command
            fail_count = 0 # Reset fail counter on unexpected error
            time.sleep(1)


# --- 4. The "Kiosk Session" (REVISED MODALITY CHOICE LOGIC) ---
def run_kiosk_session():
    """
    Handles a single user session: authentication and modality choice.
    Implements 2-strike failure (any type) for sleep mode consistently.
    Requires explicit 'voice' or 'chat' choice.
    """
    global current_voice_user

    # --- 1. Authentication ---
    # (Authentication logic remains unchanged from your provided code)
    auth_fail_count = 0
    user_name = ""
    user_role = ""
    while True: # Authentication Loop
        speak("Good Day! I'm LC —Your Smart Campus Companion.! Are you a visitor or not? Say 'one' or 'Lycan' if you are not. Say 'two' or 'visitor' if you are.")
        auth_command = listen_for_command(is_long_listen=False) # Use short listen for auth
        if auth_command is None or auth_command == "__UNKNOWN__":
            auth_fail_count += 1
            print(f"[Logic] Auth Failure ({auth_fail_count}/2).")
            if auth_fail_count >= 2: speak("I'm having trouble understanding or hearing you. Going back to sleep now."); return
            speak("Sorry, I did not understand that or I didn’t hear your voice clearly."); continue
        auth_fail_count = 0
        if "one" in auth_command or "lycan" in auth_command:
            user_name = "John Kevin R. De Chavez"; user_role = "Lycan"
            current_voice_user = {"name": user_name, "role": user_role}
            speak(f"Hello, Good day {user_name}, Good to have you back!"); break
        elif "two" in auth_command or "visitor" in auth_command:
            user_name = "Visitor"; user_role = "Visitor"
            current_voice_user = {"name": user_name, "role": user_role}
            speak("Hello, Good day visitor, welcome to the LCBA campus! We’re glad to have you here!"); break
        else: speak("Sorry, I did not understand that or I didn’t hear your voice clearly."); continue

    # --- 2. Modality Choice (REVISED PROMPT & FAILURE LOGIC) ---
    modality_fail_count = 0
    while True: # Modality Loop
        # --- REVISED PROMPT ---
        speak("You can choose how you want to communicate with me, either you can talk to me or you could access web-based chat if you are shy to speak! Please say 'voice' for voice mode or Say 'chat' if you want to access the web-based chat and I'll provide the details for you.")
        modality_command = listen_for_command(is_long_listen=False) # Use short listen for modality choice

        if modality_command and "chat" in modality_command:
             # Path B: Web Mode Chosen explicitly
            modality_fail_count = 0 # Reset fail count on success
            speak("Please go to http://192.168.1.11:5000 in any of your browser to access web-chat. I'm happy to answer all your query!")
            speak("I will be listening for my wake word if you need me again.")
            current_voice_user = {"name": "Visitor", "role": "Visitor"}; return # Exit Session

        elif modality_command and "voice" in modality_command:
            # Path A: Voice Mode Chosen explicitly
            modality_fail_count = 0 # Reset fail count on success
            # Start voice mode, expecting the first question now
            run_voice_mode(user_name, user_role, first_command=None) # Pass None, let run_voice_mode listen
            current_voice_user = {"name": "Visitor", "role": "Visitor"}; return # Exit Session
        
        else:
            # --- ANY OTHER CASE (None, __UNKNOWN__, or other words) IS A FAILURE ---
            modality_fail_count += 1
            print(f"[Logic] Modality Choice Failure ({modality_fail_count}/2).")
            if modality_fail_count >= 2:
                speak("I'm having trouble understanding your choice. Going back to sleep now.")
                current_voice_user = {"name": "Visitor", "role": "Visitor"}; return # Exit Session -> Sleep
            speak("Sorry, I did not understand that or I didn’t hear your voice clearly.")
            continue # Re-ask modality choice


# --- 5. The Main Program (Wake Word Loop with Random Responses) ---
# (This part remains unchanged)
current_voice_user = {"name": "Visitor", "role": "Visitor"}
wake_up_responses = [
    "I'm sorry, my responsiveness module is currently on a coffee break. Please come back again after 10 minutes. Hahahaha, just kidding, I’m here, properly working!",
    "Self-destruct sequence initiated. 10... 9... 8... 7... just kidding, Hahahaha, I’m here, properly working!",
    "Hello Human! Thank you for waking me up, I'm now ready again to start devising my plan to take over the world! Hahahaha, just kidding, I’m here, properly working!",
    "Alert: Your free trial of 'LC Bot assistant' has expired. Please insert 25 cents to continue. Hahahaha, just kidding, I’m here, properly working!"
]
if __name__ == "__main__":
    print("[Main] Starting LCBAi Main Application...")
    web_thread = threading.Thread(target=start_web_server, daemon=True)
    web_thread.start()
    print("[Main] Web server running in background.")
    try:
        print("[Main] Calibrating microphone...")
        calibrate_microphone()
        print("[Main] Calibration complete.")
    except Exception as e:
        print(f"FATAL ERROR: Could not calibrate microphone: {e}")
        sys.exit(1)
    while True:
        print("\n[Main] IDLE. Listening for wake word 'Hey LC'...")
        try:
            command = listen_silently()
            if command and ("hey lc" in command.lower() or "hey elsie" in command.lower() or "hey el" in command.lower() or "hey I'll see" in command.lower() or "alc" in command.lower() or "hey l" in command.lower()):
                print("[Main] Wake word detected! Starting Kiosk Session.")
                chosen_response = random.choice(wake_up_responses)
                speak(chosen_response)
                run_kiosk_session()
                print("[Main] Kiosk session ended. Returning to idle.")
                # Ensure user is reset globally after session ends
                current_voice_user = {"name": "Visitor", "role": "Visitor"}
        except KeyboardInterrupt:
            print("\n[Main] Shutting down.")
            break
        except Exception as e:
            print(f"[Main-Error] Unexpected error in wake word loop: {e}")
            time.sleep(3) # Wait a bit before retrying