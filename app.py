from flask import Flask, render_template, request, jsonify
# Make sure logic_controller uses the correct speak import if needed,
# but app.py itself doesn't call speak directly.
from logic_controller import get_smart_response

app = Flask(__name__)

# This global dictionary stores the *web chat* user's state.
current_user = {
    "name": "Visitor",
    "role": "Visitor"
}

@app.route("/")
def home():
    """Serves the main chat page (index.html)."""
    return render_template("index.html")

# --- WEB AUTH ROUTES ---

@app.route("/1", methods=["POST"])
def mock_login_lycan():
    """Logs in the mock Lycan user."""
    global current_user
    current_user["name"] = "John Kevin R. De Chavez"
    current_user["role"] = "Lycan"
    print(f"[Web Log] MOCK LOGIN SUCCESS: User is now {current_user['name']}")
    return jsonify({"response": f"Access Granted. Welcome, {current_user['name']}! You are now logged in as a Lycan. You may now proceed with your question."})

@app.route("/2", methods=["POST"])
def set_visitor():
    """Sets the user to Visitor mode."""
    global current_user
    current_user["name"] = "Visitor"
    current_user["role"] = "Visitor"
    print(f"[Web Log] User set to Visitor.")
    return jsonify({"response": "You are now chatting as a Visitor. Welcome to our campus! You may now proceed with your question."})

@app.route("/logout", methods=["POST"])
def logout():
    """Logs the user out, resets to Visitor, and sends a specific logout signal."""
    global current_user
    logged_out_name = current_user["name"]
    current_user["name"] = "Visitor"
    current_user["role"] = "Visitor"
    print(f"[Web Log] User {logged_out_name} logged out.")

    # --- UPDATED RESPONSE ---
    # Send a specific structure to signal logout completion to JavaScript
    final_message = ("You have been logged out. Remember the website address details "
                     "so you can access this directly next time if you want to have a talk with me again! "
                     "Have a good day!")
    return jsonify({
        "response": final_message,
        "action": "logout_complete" # Signal for JavaScript
        })
    # --- END OF UPDATE ---

# --- MAIN CHAT ROUTE ---

@app.route("/chat", methods=["POST"])
def chat():
    """Handles all normal chat messages."""
    user_message = request.json["message"]
    user_name = current_user["name"] # Get the logged-in user's name

    # Call our REAL smart logic controller
    try:
        bot_response = get_smart_response(user_message, user_name)
    except Exception as e:
        print(f"[App Error] Error getting smart response: {e}")
        bot_response = "Sorry, I encountered an internal error trying to process your request."

    return jsonify({"response": bot_response if bot_response else "I'm sorry, I couldn't process that."})

if __name__ == "__main__":
    # This block is not strictly necessary if always run via main.py, but good for testing
    print("--- Starting LCBAi SMART Web Server (Standalone Mode) ---")
    print("This file is not meant to be run directly for the full application. Run main.py instead.")
    # Use debug=True only for standalone testing, False when run by main.py
    app.run(host='0.0.0.0', port=5000, debug=True)