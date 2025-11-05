import os  # We need this to read the secret API key from the environment
from openai import OpenAI

# --- 1. Load the API Key ---
# This looks for the 'OPENAI_API_KEY' you set in your .bashrc file
api_key = os.getenv("OPENAI_API_KEY")

# Check if the key was found. If not, print an error and exit.
if not api_key:
    print("Error: OPENAI_API_KEY environment variable not set.")
    print("Please follow Step 0.7 from Phase 0 to set your key.")
    exit()

# --- 2. Initialize the OpenAI Client ---
# This is how we connect to OpenAI's servers.
# It will automatically use the api_key variable.
try:
    client = OpenAI(api_key=api_key)
    print("[AI Log] OpenAI client initialized successfully.")
except Exception as e:
    print(f"[AI Log] Error initializing OpenAI client: {e}")
    exit()

# --- 3. Define the AI's Personality (System Prompt) ---
# This is the MOST important part for controlling your bot.
# It tells the AI HOW to behave.
SYSTEM_PROMPT = """
You are LC, the official AI assistant for the LCBA school.
Your personality is helpful, friendly, and professional.
You ONLY answer questions related to the school (like history, mission, vision,
locations, or office hours).
If a user asks about anything else (like the weather, politics, or celebrities),
you must politely decline and remind them you only answer school questions.
"""

def ask_lcba_ai(user_question):
    """
    Sends a question to the AI and gets a response.
    """
    print(f"\n[AI Log] Sending query to AI: '{user_question}'")
    try:
        # This is the actual API call
        response = client.chat.completions.create(
            model="gpt-5-nano",  # This is a fast and cheap model, good for testing
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_question}
            ]
        )
        
        # Get the AI's text reply from the response
        answer = response.choices[0].message.content
        return answer
        
    except Exception as e:
        print(f"[AI Log] Error calling OpenAI API: {e}")
        return "I'm sorry, I'm having trouble connecting to my brain right now."

# --- 4. Let's Test It! ---
# This part only runs when you execute the file directly
if __name__ == "__main__":
    print("--- Testing AI Brain (Phase 1) ---")
    
    # Test 1: A valid, school-related question
    question1 = "Hello! Can you tell me about the school's history?"
    answer1 = ask_lcba_ai(question1)
    
    print("\n--- Test 1 Result ---")
    print(f"User: {question1}")
    print(f"LCBAi: {answer1}")
    
    # Test 2: An invalid, off-topic question
    question2 = "What is the weather like in Paris?"
    answer2 = ask_lcba_ai(question2)
    
    print("\n--- Test 2 Result ---")
    print(f"User: {question2}")
    print(f"LCBAi: {answer2}")