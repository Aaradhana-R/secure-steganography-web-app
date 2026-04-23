from flask import Flask, render_template, request
import os

from steg import hide_message, extract_message, detect_message
from audio_secure import encode_audio, decode_audio
from video_steg import encode_video, decode_video

app = Flask(__name__)

UPLOAD_FOLDER = "static"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ================= IMAGE =================
@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    output_image = None

    if request.method == "POST":
        action = request.form["action"]
        file = request.files["image"]
        password = request.form.get("password", "")

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        if action == "hide":
            message = request.form["message"]
            output_image = hide_message(filepath, message, password)
            result = "✅ Message hidden securely!"

        elif action == "extract":
            msg = extract_message(filepath, password)
            result = msg if msg else "❌ Incorrect password or no message"

        elif action == "detect":
            found = detect_message(filepath)
            result = "⚠️ Hidden data detected!" if found else "✅ No hidden data"

    return render_template("index.html", result=result, output_image=output_image)


# ================= AUDIO =================
@app.route("/audio", methods=["GET", "POST"])
def audio():
    result = ""
    file_out = None

    if request.method == "POST":
        action = request.form["action"]
        file = request.files["file"]
        password = request.form["password"]

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        if action == "encode":
            file_out = "output_audio.wav"
            message = request.form["message"]
            encode_audio(filepath, f"static/{file_out}", message, password)
            result = "✅ Audio encoded successfully!"

        elif action == "decode":
            msg = decode_audio(filepath, password)
            result = msg if msg else "❌ No message or wrong password"

    return render_template("audio.html", result=result, file=file_out)


# ================= VIDEO =================
@app.route("/video", methods=["GET", "POST"])
def video():
    result = ""
    file_out = None

    if request.method == "POST":
        action = request.form["action"]
        file = request.files["file"]
        password = request.form.get("password", "")

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        if action == "encode":
            file_out = "output_video.avi"
            encode_video(filepath, "Secret Video Message", password)
            result = "✅ Video encoded successfully!"

        elif action == "decode":
            msg = decode_video(filepath, password)
            result = msg if msg else "❌ No message or wrong password"

    return render_template("video.html", result=result, file=file_out)


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)