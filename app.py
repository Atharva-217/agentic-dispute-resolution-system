from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from agents.orchestrator import OrchestratorAgent
from core.db import authenticate_user
from tools.image_analyzer import analyze_image
import os

app = Flask(__name__)
app.secret_key = "supersecretkey" # Defined after 'app'

agent = OrchestratorAgent()

@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("chat.html", name=session.get("name", "User"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = authenticate_user(email, password)

        if user:
            session["user_id"] = user["customer_id"]
            session["name"] = user["name"]
            return redirect(url_for("home"))
        return "Invalid credentials", 401

    return render_template("login.html")

@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    # 1. Handle Input (Detect if it's JSON or Multipart FormData)
    if request.is_json:
        user_input = request.json.get("message")
        image = None
    else:
        user_input = request.form.get("message")
        image = request.files.get("image")
    
    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    # 2. Process Text through Orchestrator
    # This generates our 'steps', 'intent', and initial 'decision'
    result = agent.process(user_input, session["user_id"])

    # 3. Image Analysis Fusion
    if image:
        try:
            # Add a 'thinking step' for the UI
            result["steps"].append("⏳ Analyzing uploaded image...")
            
            image_path = "temp_upload.jpg"
            image.save(image_path)
            
            image_result = analyze_image(image_path)
            result["image_analysis"] = image_result
            
            # Logic Fusion: Override or supplement the reason based on visual evidence
            if image_result.get("damaged") and image_result.get("confidence", 0) > 0.7:
                result["reason"] += " | Evidence: Image confirms physical damage."
                result["steps"].append("✔ Visual evidence verified")
            else:
                result["reason"] += " | Evidence: Image analysis inconclusive."
                result["steps"].append("⚠ Image analysis inconclusive")
            
            # Cleanup temp file
            if os.path.exists(image_path):
                os.remove(image_path)
                
        except Exception as e:
            print(f"Image processing failed: {e}")
            result["steps"].append("✖ Image processing failed")

    # 4. Final Return
    return jsonify(result)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)