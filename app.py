"""
AI Healthcare Assistant - Flask Application
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import traceback
import sys
import os
import json
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename

# Ensure UTF-8 encoding for console output
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

from config import (
    SECRET_KEY,
    UPLOAD_FOLDER,
    ALLOWED_EXTENSIONS,
    HISTORY_FOLDER,
    MAX_HISTORY_FILES,
    DEFAULT_THEME,
    VALID_THEMES,
    HOST,
    PORT,
    DEBUG,
)

print("=" * 60)
print("Starting AI Healthcare Assistant...")
print("=" * 60)

try:
    print("[1] Importing HealthcareChatbot...")
    from chatbot import HealthcareChatbot
    print("[✓] HealthcareChatbot imported successfully.")

except Exception as e:
    print("[✗] Failed to import chatbot.py")
    traceback.print_exc()
    sys.exit(1)

try:
    print("[2] Creating Flask app...")
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB
    print("[✓] Flask app created.")

except Exception as e:
    print("[✗] Failed to create Flask app")
    traceback.print_exc()
    sys.exit(1)

try:
    print("[3] Loading AI model...")
    bot = HealthcareChatbot()
    if bot.is_model_loaded():
        print("[✓] AI model loaded successfully.")
    else:
        print("[⚠] AI model not loaded — running in fallback mode.")
    print("[✓] HealthcareChatbot initialized.")

except Exception as e:
    print("[✗] Failed to initialize HealthcareChatbot")
    traceback.print_exc()
    sys.exit(1)

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(HISTORY_FOLDER, exist_ok=True)


# ======================================================
# Helper Functions
# ======================================================

def allowed_file(filename):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_file(filepath):
    """Extract text content from uploaded files."""
    ext = filepath.rsplit(".", 1)[1].lower()
    text = ""

    if ext == "txt" or ext == "md":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

    elif ext == "csv":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

    elif ext == "pdf":
        try:
            import PyPDF2
            with open(filepath, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
        except ImportError:
            text = "[PDF support requires PyPDF2. Please install it: pip install PyPDF2]"
        except Exception as e:
            text = f"[Error reading PDF: {str(e)}]"

    return text


def save_chat_session(messages, session_id=None):
    """Save a chat session to a JSON file."""
    if not session_id:
        session_id = str(uuid.uuid4())

    # Clean up old sessions if too many
    sessions = get_chat_sessions()
    if len(sessions) >= MAX_HISTORY_FILES:
        # Delete oldest sessions
        for s in sorted(sessions, key=lambda x: x.get("created_at", ""))[:len(sessions) - MAX_HISTORY_FILES + 1]:
            filepath = os.path.join(HISTORY_FOLDER, s["id"] + ".json")
            if os.path.exists(filepath):
                os.remove(filepath)

    filepath = os.path.join(HISTORY_FOLDER, session_id + ".json")
    data = {
        "id": session_id,
        "messages": messages,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return session_id


def get_chat_sessions():
    """Get list of all chat sessions."""
    sessions = []
    if not os.path.exists(HISTORY_FOLDER):
        return sessions

    for filename in os.listdir(HISTORY_FOLDER):
        if filename.endswith(".json"):
            filepath = os.path.join(HISTORY_FOLDER, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # Get first user message as title
                title = "New Chat"
                for msg in data.get("messages", []):
                    if msg.get("role") == "user":
                        title = msg.get("content", "")[:50]
                        if len(msg.get("content", "")) > 50:
                            title += "..."
                        break
                sessions.append({
                    "id": data.get("id", filename.replace(".json", "")),
                    "title": title,
                    "created_at": data.get("created_at", ""),
                    "updated_at": data.get("updated_at", ""),
                    "message_count": len(data.get("messages", [])),
                })
            except Exception:
                continue

    # Sort by updated_at descending
    sessions.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
    return sessions


def load_chat_session(session_id):
    """Load a specific chat session."""
    filepath = os.path.join(HISTORY_FOLDER, session_id + ".json")
    if not os.path.exists(filepath):
        return None

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception:
        return None


def delete_chat_session(session_id):
    """Delete a chat session."""
    filepath = os.path.join(HISTORY_FOLDER, session_id + ".json")
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False


def clear_all_sessions():
    """Delete all chat sessions."""
    if os.path.exists(HISTORY_FOLDER):
        for filename in os.listdir(HISTORY_FOLDER):
            if filename.endswith(".json"):
                filepath = os.path.join(HISTORY_FOLDER, filename)
                os.remove(filepath)


# ======================================================
# Routes
# ======================================================

@app.route("/")
def home():
    print("Home page requested")
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """Non-streaming chat endpoint (backward compatibility)."""
    try:
        data = request.get_json()

        if not data or "message" not in data:
            return jsonify({"response": "No message received."}), 400

        question = data["message"]
        role = data.get("role", "Patient")
        print(f"User: {question} (role: {role})")

        answer = bot.ask(question, role)
        print(f"Bot: {answer[:100]}...")

        return jsonify({
            "response": answer,
            "model_loaded": bot.is_model_loaded(),
        })

    except Exception as e:
        print("[✗] Error while processing chat request")
        traceback.print_exc()
        return jsonify({
            "response": "Internal Server Error"
        }), 500


@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    """Streaming chat endpoint using Server-Sent Events (SSE)."""
    try:
        data = request.get_json()

        if not data or "message" not in data:
            return jsonify({"response": "No message received."}), 400

        question = data["message"]
        role = data.get("role", "Patient")
        file_content = data.get("file_content", "")
        print(f"User: {question} (role: {role})")

        def generate():
            try:
                if file_content:
                    # Analyze file content
                    answer = bot.analyze_file(file_content, question)
                else:
                    answer = bot.ask(question, role)

                if not answer:
                    answer = "Sorry, I couldn't generate a response."

                # Stream the response character by character for a smooth typing effect
                for i in range(len(answer)):
                    yield answer[i]

            except Exception as e:
                yield f"\n\nError: {str(e)}"

        return app.response_class(
            generate(),
            mimetype="text/event-stream"
        )

    except Exception as e:
        print("[✗] Error while processing streaming chat request")
        traceback.print_exc()
        return jsonify({
            "response": "Internal Server Error"
        }), 500


@app.route("/upload", methods=["POST"])
def upload_file():
    """Handle file uploads."""
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file provided."}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "No file selected."}), 400

        if not allowed_file(file.filename):
            return jsonify({
                "error": f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Save the file
        filename = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_name)
        file.save(filepath)

        # Extract text
        text_content = extract_text_from_file(filepath)

        if not text_content.strip():
            return jsonify({
                "error": "Could not extract text from the file.",
                "filename": filename,
            }), 400

        # Clean up the uploaded file (we only need the text)
        try:
            os.remove(filepath)
        except Exception:
            pass

        return jsonify({
            "success": True,
            "filename": filename,
            "content": text_content,
            "char_count": len(text_content),
        })

    except Exception as e:
        print("[✗] Error during file upload")
        traceback.print_exc()
        return jsonify({"error": "File upload failed."}), 500


@app.route("/history", methods=["GET"])
def history_list():
    """Get list of all chat sessions."""
    sessions = get_chat_sessions()
    return jsonify({"sessions": sessions})


@app.route("/history/<session_id>", methods=["GET"])
def history_get(session_id):
    """Get a specific chat session."""
    session = load_chat_session(session_id)
    if session is None:
        return jsonify({"error": "Session not found."}), 404
    return jsonify(session)


@app.route("/history/save", methods=["POST"])
def history_save():
    """Save a chat session."""
    try:
        data = request.get_json()
        messages = data.get("messages", [])
        session_id = data.get("session_id", None)

        saved_id = save_chat_session(messages, session_id)
        return jsonify({"success": True, "session_id": saved_id})

    except Exception as e:
        print("[✗] Error saving chat history")
        traceback.print_exc()
        return jsonify({"error": "Failed to save chat history."}), 500


@app.route("/history/delete/<session_id>", methods=["DELETE"])
def history_delete(session_id):
    """Delete a chat session."""
    success = delete_chat_session(session_id)
    if success:
        return jsonify({"success": True, "message": "Chat deleted."})
    return jsonify({"error": "Chat not found."}), 404


@app.route("/history/clear", methods=["POST"])
def history_clear():
    """Clear all chat sessions."""
    clear_all_sessions()
    return jsonify({"success": True, "message": "All chats cleared."})


@app.route("/theme", methods=["GET", "POST"])
def theme():
    """Get or set the current theme."""
    if request.method == "GET":
        theme = request.args.get("theme", DEFAULT_THEME)
        if theme not in VALID_THEMES:
            theme = DEFAULT_THEME
        return jsonify({"theme": theme})

    # POST
    data = request.get_json() or {}
    theme = data.get("theme", DEFAULT_THEME)
    if theme not in VALID_THEMES:
        theme = DEFAULT_THEME
    return jsonify({"theme": theme, "success": True})


@app.route("/status", methods=["GET"])
def status():
    """Get application status."""
    return jsonify({
        "status": "running",
        "model_loaded": bot.is_model_loaded(),
        "model_name": "TinyLlama 1.1B",
        "features": {
            "streaming": True,
            "file_upload": True,
            "chat_history": True,
            "theme_change": True,
            "delete_chat": True,
            "responsive": True,
        },
    })


if __name__ == "__main__":
    print("=" * 60)
    print("Starting Flask Server...")
    print(f"URL: http://{HOST}:{PORT}")
    print("=" * 60)

    try:
        app.run(
            host=HOST,
            port=PORT,
            debug=DEBUG
        )
    except Exception:
        print("[✗] Flask failed to start")
        traceback.print_exc()
