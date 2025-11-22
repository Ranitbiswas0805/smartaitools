from flask import Flask, request, send_file, send_from_directory, jsonify, render_template
from gtts import gTTS
from PIL import Image
import io
import os

app = Flask(__name__, template_folder="../templates", static_folder="../static")

# ---------------------------
#  FOLDERS
# ---------------------------
IMAGES_FOLDER = "../images"
os.makedirs(IMAGES_FOLDER, exist_ok=True)

# ---------------------------
# HOME PAGE
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------
# TTS API
# ---------------------------
@app.route("/api/tts", methods=["POST"])
def tts_api():
    data = request.get_json()
    text = data.get("text", "")

    if not text.strip():
        return "No text provided", 400

    tts = gTTS(text)
    mp3 = io.BytesIO()
    tts.write_to_fp(mp3)
    mp3.seek(0)

    return send_file(mp3, mimetype="audio/mpeg")


# ---------------------------
# AI SUMMARIZER API (UPGRADED REAL SUMMARY)
# ---------------------------
@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json()
    text = data.get("text", "")

    if not text.strip():
        return jsonify({"error": "No text provided"}), 400

    # Split into sentences
    sentences = [s.strip() for s in text.split(".") if s.strip()]
    if len(sentences) == 0:
        return jsonify({"summary": text})

    # Build word frequency table
    freq = {}
    for sentence in sentences:
        for word in sentence.lower().split():
            if word not in ["the", "is", "a", "an", "of", "and", "to", "in"]:  # stopwords
                freq[word] = freq.get(word, 0) + 1

    # Score sentences
    scores = {}
    for sentence in sentences:
        score = 0
        for word in sentence.lower().split():
            score += freq.get(word, 0)
        scores[sentence] = score

    # Pick top 2 important sentences
    sorted_sentences = sorted(scores, key=scores.get, reverse=True)
    top_sentences = sorted_sentences[:2]

    summary = ". ".join(top_sentences) + "."

    return jsonify({"summary": summary})


# ---------------------------
# IMAGE RESIZER API
# ---------------------------
@app.route("/resize", methods=["POST"])
def resize_image():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    width = int(request.form["width"])
    height = int(request.form["height"])

    img = Image.open(file)
    resized = img.resize((width, height))

    filename = "resized.png"
    save_path = os.path.join(IMAGES_FOLDER, filename)
    resized.save(save_path)

    return jsonify({
        "success": True,
        "image_url": f"/images/{filename}"
    })


# ---------------------------
# SERVE RESIZED IMAGE
# ---------------------------
@app.route("/images/<filename>")
def serve_image(filename):
    return send_from_directory(IMAGES_FOLDER, filename)


if __name__ == "__main__":
    app.run(debug=True)
