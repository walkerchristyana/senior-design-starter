"""
Minimal local-LLM chat app. Starter code for Senior Design HW1-HW5.

Run it:
    python app.py
Then open http://localhost:5000

No deployment, no API keys, no model download required to get this
running. It uses MockModelClient by default (see model_client.py).
"""

from flask import Flask, render_template, request, jsonify, session

from model_client import MockModelClient

app = Flask(__name__)

# Flask needs a secret key to store session data.
# This is fine for this local homework application.
app.secret_key = "senior-design-hw1"

model_client = MockModelClient()


def get_conversation():
    """Return the conversation stored for the current browser session."""
    return session.get("conversation", [])


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/history", methods=["GET"])
def history():
    """Return the full conversation for the current session."""
    return jsonify({"history": get_conversation()})


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "message is required"}), 400

    # TODO (HW1, "system-prompt selector"): if you pick this feature,
    # read a chosen preset (e.g. "concise" / "detailed" / "casual")
    # from the request body and turn it into a real system_prompt
    # string passed to model_client.chat() below.
    system_prompt = None

    # Load this user's existing conversation.
    conversation = get_conversation()

    conversation.append({
        "role": "user",
        "content": user_message
    })

    reply = model_client.chat(
        conversation,
        system_prompt=system_prompt
    )

    conversation.append(reply)

    # Save the updated conversation back into this user's session.
    session["conversation"] = conversation

    response_payload = {"reply": reply["content"]}

    # TODO (HW1, "token-count display"): if you pick this feature,
    # compute a token count for the conversation (a simple whitespace
    # split is a fine approximation, you don't need a real tokenizer)
    # and include it in response_payload.

    return jsonify(response_payload)


# TODO (HW1, "regenerate-response button"): if you pick this feature,
# add a route (e.g. POST /api/regenerate) that drops the last
# assistant reply and asks model_client for a new one using the same
# last user message.


@app.route("/api/reset", methods=["POST"])
def reset():
    """Clear the conversation for the current browser session."""
    session.pop("conversation", None)
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)