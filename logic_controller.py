# --- ADD THIS IMPORT AT THE TOP ---
from voice_manager import speak
# ---------------------------------

# We are importing the functions we built in Phase 1 and Phase 2
from test_ai import ask_lcba_ai, SYSTEM_PROMPT
from database_manager import fetch_school_info
import re

print("[Logic] Controller Initialized.")

def get_smart_response(user_question, user_name="Visitor"):
    """
    This is the new "master" function. It checks the database first,
    and only if it can't find an answer does it ask the AI.
    It now includes a notice before calling the API.
    """

    print(f"[Logic] New query from {user_name}: '{user_question}'")

    # --- 1. Check for simple keywords ---
    clean_q = user_question.lower()

    # (Keep all your existing keyword checks here...)
    if re.search(r'\bmission\b', clean_q):
        print("[Logic] Found 'mission' keyword. Fetching from DB.")
        db_result = fetch_school_info('mission')
        return db_result if db_result else "I found the keyword 'mission', but couldn't retrieve the details from the database."

    if re.search(r'\bvision\b', clean_q):
        print("[Logic] Found 'vision' keyword. Fetching from DB.")
        db_result = fetch_school_info('vision')
        return db_result if db_result else "I found the keyword 'vision', but couldn't retrieve the details from the database."

    if re.search(r'\bregistrar\b', clean_q):
        if re.search(r'\bhours\b', clean_q):
            print("[Logic] Found 'registrar hours' keywords. Fetching from DB.")
            db_result = fetch_school_info('registrar_hours')
            return db_result if db_result else "I found keywords for registrar hours, but couldn't retrieve the details from the database."
        if re.search(r'\blocation\b', clean_q):
            print("[Logic] Found 'registrar location' keywords. Fetching from DB.")
            db_result = fetch_school_info('registrar_location')
            return db_result if db_result else "I found keywords for registrar location, but couldn't retrieve the details from the database."

    if re.search(r'\blibrary\b', clean_q) and re.search(r'\bhours\b', clean_q):
        print("[Logic] Found 'library hours' keywords. Fetching from DB.")
        db_result = fetch_school_info('library_hours')
        return db_result if db_result else "I found keywords for library hours, but couldn't retrieve the details from the database."

    # --- 2. If no keywords found, ask the AI ---
    print("[Logic] No keywords found. Asking AI...")

    # --- ADD THIS SPEAK CALL ---
    # Check if speak function exists before calling (might be called from web context)
    try:
        speak("Okay, I need to consult my knowledge base for that. Please wait a moment.")
    except NameError: # speak might not be globally defined if run standalone
         print("[Logic] Speak function not available, skipping API notice.")
    # ---------------------------

    ai_context = f"A user named {user_name} asked: {user_question}"
    try:
        ai_response = ask_lcba_ai(ai_context)
        return ai_response
    except Exception as e:
        print(f"[Logic Error] Failed to get response from AI: {e}")
        return "I'm sorry, I encountered an issue trying to process that request with my AI knowledge base."

# (Keep the __main__ test block if you want for standalone testing)
# if __name__ == "__main__":
#     # You might need to mock or remove the speak call here if testing standalone
#     print("\n--- Testing Logic Controller ---")
#     q1 = "What is the school's mission?"
#     print(f"User: {q1}\nLCBAi: {get_smart_response(q1)}")
#     q2 = "What's the school's mascot?"
#     print(f"\nUser: {q2}\nLCBAi: {get_smart_response(q2)}")