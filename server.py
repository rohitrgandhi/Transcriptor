"""
Web Server (Flask) — GPT-4o Edition
=====================================
Flask is a lightweight Python web framework.
Think of it as a "waiter" that takes requests from the browser
and hands them off to our Python backend.

Routes this server handles:
  GET  /                    → Serves the web UI (frontend.html)
  POST /analyze             → Receives YouTube URL, runs pipeline, returns JSON
  GET  /download/<filename> → Lets the user download the .txt file
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
import os
import traceback

# Import our backend logic (all the GPT-4o stuff lives there)
from backend import process_youtube_video

# ─────────────────────────────────────────────
# Create the Flask app
# ─────────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Allow the browser to communicate with this server


# Load the HTML frontend from file
def load_frontend():
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend.html")
    with open(frontend_path, "r", encoding="utf-8") as f:
        return f.read()


# ─────────────────────────────────────────────
# Route 1: Serve the web UI
# ─────────────────────────────────────────────
@app.route("/")
def index():
    """Returns the HTML page to the browser when you visit localhost:5000"""
    return render_template_string(load_frontend())


# ─────────────────────────────────────────────
# Route 2: Analyze a YouTube video
# ─────────────────────────────────────────────
@app.route("/analyze", methods=["POST"])
def analyze():
    """
    The browser sends a YouTube URL here as JSON.
    We run the full pipeline and send back the results as JSON.

    JSON = JavaScript Object Notation
    It's the standard way to send structured data between a browser and server.

    Example request body:  { "url": "https://youtube.com/watch?v=..." }
    Example response:      { "success": true, "analysis": "...", ... }
    """
    try:
        # Parse the incoming JSON data from the browser
        data = request.get_json()
        youtube_url = data.get("url", "").strip()

        # Validate the URL
        if not youtube_url:
            return jsonify({"error": "No URL provided. Please paste a YouTube link."}), 400

        # Run the full pipeline: URL → Transcript → GPT-4o → File
        result = process_youtube_video(youtube_url)

        # Send results back to the browser
        # We truncate the raw transcript preview to 3000 chars to keep response size small
        transcript_preview = (
            result["transcript"][:3000] + "\n\n[... transcript continues in downloaded file ...]"
            if len(result["transcript"]) > 3000
            else result["transcript"]
        )

        return jsonify({
            "success": True,
            "video_id": result["video_id"],
            "analysis": result["analysis"],
            "transcript": transcript_preview,
            "transcript_length": result["transcript_length"],
            "filename": result["filename"],
        })

    except Exception as e:
        # Print the full error to your terminal for debugging
        print("\n❌ ERROR:\n")
        print(traceback.format_exc())
        # Send a readable error message back to the browser
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
# Route 3: Download the output .txt file
# ─────────────────────────────────────────────
@app.route("/download/<filename>")
def download(filename):
    """
    When the user clicks "Download", the browser calls this route.
    We send the saved .txt file as an attachment.
    """
    # Safety check: only allow expected filenames
    if not filename.startswith("transcript_") or not filename.endswith(".txt"):
        return jsonify({"error": "Invalid filename"}), 400

    filepath = os.path.join(os.getcwd(), filename)

    if not os.path.exists(filepath):
        return jsonify({"error": "File not found. Please analyze a video first."}), 404

    return send_file(filepath, as_attachment=True)


# ─────────────────────────────────────────────
# Start the server
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  YouTube Transcript Analyzer — GPT-4o Edition")
    print("=" * 50)
    print("🌐 Web server starting...")
    print("📌 Open your browser → http://localhost:5000")
    print("=" * 50 + "\n")

    # debug=True → shows detailed errors in browser (use only during development)
    app.run(debug=True, port=5000)
