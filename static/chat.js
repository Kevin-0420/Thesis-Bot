document.addEventListener("DOMContentLoaded", () => {

    const chatBox = document.getElementById("chat-box");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    // --- NEW: Function to display the initial auth prompt ---
    function displayAuthPrompt() {
         addMessage("Hello! I'm LC! Before accessing the chat, are you a Lycan or a visitor? Type /1 if you are already a Lycan, Type /2 if you are a visitor.", "bot");
    }
    // --- END NEW FUNCTION ---

    function sendMessage() {
        const messageText = userInput.value.trim();
        if (messageText === "") return;

        // Display the user's message (except for initial auth commands)
        // Let's hide the /1, /2, /logout commands from the user's side for cleaner look
        if (!["/1", "/2", "/logout"].includes(messageText)) {
            addMessage(messageText, "user");
        }
        userInput.value = ""; // Clear input

        let route = "/chat"; // Default route
        let isChatCommand = true;

        // --- Check for special commands ---
        if (messageText === "/1") {
            route = "/1";
            isChatCommand = false;
        } else if (messageText === "/2") {
            route = "/2";
            isChatCommand = false;
        } else if (messageText === "/logout") {
            route = "/logout";
            isChatCommand = false;
        }

        // --- Handle all non-chat commands (login, logout, etc.) ---
        if (!isChatCommand) {
            fetch(route, {
                method: "POST"
            })
            .then(response => {
                if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
                return response.json();
             })
            .then(data => {
                addMessage(data.response, "bot"); // Show command response

                // --- NEW: Check if this was the logout command ---
                if (data.action === "logout_complete") {
                    // Display the initial authentication prompt again after logout message
                    displayAuthPrompt();
                }
                // --- END NEW CHECK ---
            })
            .catch(error => {
                console.error("Error processing command:", error);
                addMessage("Sorry, there was an error processing that command.", "bot");
            });
            return; // Stop here
        }

        // --- Normal Chat Logic ---
        fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json", },
            body: JSON.stringify({ message: messageText }),
        })
        .then(response => {
             if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
             return response.json();
        })
        .then(data => {
            // 1. Add the bot's answer
            addMessage(data.response, "bot");
            // 2. Add the follow-up message
            addMessage("If you wish to continue, just proceed with your next query. If you are done with your queries, you can type /logout to logout your user authentication.", "bot-quiet");
        })
        .catch(error => {
            console.error("Error during chat fetch:", error);
            addMessage("Sorry, I'm having trouble connecting to the server or processing your request.", "bot");
        });
    }

    // Function to add a new message bubble to the chat box
    function addMessage(text, sender) {
        const messageElement = document.createElement("div");
        messageElement.classList.add("message", sender);
        const pElement = document.createElement("p");
        pElement.textContent = text;
        messageElement.appendChild(pElement);
        chatBox.appendChild(messageElement);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    // --- Call the auth prompt on initial load ---
    // We remove the initial message from index.html and add it here dynamically
    // displayAuthPrompt(); // Removed - We'll keep the initial prompt in HTML for simplicity on load

    sendBtn.addEventListener("click", sendMessage);
    userInput.addEventListener("keypress", (e) => { if (e.key === "Enter") { sendMessage(); } });
});