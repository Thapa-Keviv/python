from flask import Flask, request, send_file, jsonify
import os, tempfile
from converter import get_text_from_pdf, create_summary, save_as_audio

app = Flask(__name__)

@app.route("/")
def home():
    # Keep index.html in the same folder
    with open("index.html", encoding="utf-8") as f:
        return f.read()

@app.route("/api/convert", methods=["POST"])
def convert():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["file"]
        lang = request.form.get("lang", "en")
        length = request.form.get("length", "medium")

        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, file.filename)
            file.save(pdf_path)

            # Extract text
            text = get_text_from_pdf(pdf_path)
            if not text.strip():
                return jsonify({"error": "Could not read PDF"}), 422

            # Summarize
            summary = create_summary(text, length)

            # Convert to audio
            mp3_path = os.path.join(tmpdir, "summary.mp3")
            save_as_audio(summary, mp3_path, lang)

            return send_file(
                mp3_path,
                as_attachment=True,
                download_name="summary.mp3",
                mimetype="audio/mpeg"
            )
    except Exception as e:
        # Always return JSON error
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
