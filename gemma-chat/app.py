from flask import Flask, request, jsonify, Response, send_from_directory
import requests
import json

app = Flask(__name__, static_folder="static")

LLM_URL = "http://100.126.201.48:8002/v1/chat/completions"
MODEL_NAME = "gemma-4-27b"


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    messages = data.get("messages", [])
    stream = data.get("stream", False)

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": stream,
    }

    if stream:
        def generate():
            with requests.post(LLM_URL, json=payload, stream=True, timeout=120) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if line:
                        decoded = line.decode("utf-8")
                        if decoded.startswith("data: "):
                            yield decoded + "\n\n"
        return Response(generate(), mimetype="text/event-stream")

    try:
        resp = requests.post(LLM_URL, json=payload, timeout=120)
        resp.raise_for_status()
        return jsonify(resp.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081, debug=True)
