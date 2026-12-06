from flask import Flask, render_template, request, jsonify
import numpy as np
from src.lwe import keygen, encrypt_message, decrypt_message, N, M, Q
from src.utils import text_to_bits, bits_to_text
from src.analysis import noise_experiment, noise_graph_png, compare_with_rsa

app = Flask(__name__)

# keys are kept here while the demo is running (demo only)
state = {"secret_key": None, "bits": None}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/encrypt", methods=["POST"])
def encrypt():
    data = request.get_json()
    text = data.get("text", "")
    if text == "":
        return jsonify({"error": "Please type a message first."}), 400

    try:
        noise = int(data.get("noise", 1))
    except ValueError:
        return jsonify({"error": "Noise must be a number."}), 400
    noise = max(1, min(noise, 1000))

    # new keys for every encryption
    public_key, secret_key = keygen(noise_bound=noise)
    bits = text_to_bits(text)
    cipher = encrypt_message(public_key, bits)

    # remember what is needed for decryption
    state["secret_key"] = secret_key
    state["bits"] = bits

    # numpy arrays must become normal lists before sending as JSON
    cipher_list = [[u.tolist(), int(v)] for u, v in cipher]

    original_bytes = len(text.encode("utf-8"))
    cipher_bytes = len(bits) * (N + 1) * 2   # 2 bytes per number
    return jsonify({
        "original_bytes": original_bytes,
        "bit_count": len(bits),
        "first_bits": bits[:16],
        "matrix_shape": str(M) + " x " + str(N),
        "noise": noise,
        "pair_count": len(cipher_list),
        "cipher_bytes": cipher_bytes,
        "expansion": round(cipher_bytes / original_bytes),
        "cipher": cipher_list
    })

@app.route("/decrypt", methods=["POST"])
def decrypt():
    if state["secret_key"] is None:
        return jsonify({"error": "Encrypt a message first."}), 400

    data = request.get_json()
    try:
        cipher = [(np.array(u), int(v)) for u, v in data["cipher"]]
        bits = decrypt_message(state["secret_key"], cipher)
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Ciphertext is damaged. Encrypt again."}), 400

    # count wrong bits by comparing with the original message bits
    wrong_bits = None
    if len(bits) == len(state["bits"]):
        wrong_bits = sum(1 for a, b in zip(bits, state["bits"]) if a != b)

    # per-bit details for the first 8 bits (leftover d = noise + bit*Q/2)
    details = []
    for i in range(min(8, len(cipher))):
        u, v = cipher[i]
        d = int((v - u @ state["secret_key"]) % Q)
        original = state["bits"][i] if i < len(state["bits"]) else None
        details.append({"index": i + 1, "original": original, "d": d, "decoded": bits[i]})

    return jsonify({
        "text": bits_to_text(bits),
        "bit_count": len(bits),
        "wrong_bits": wrong_bits,
        "details": details
    })

@app.route("/noise-graph")
def noise_graph():
    bounds, rates = noise_experiment()
    return jsonify({
        "image": noise_graph_png(bounds, rates),
        "bounds": bounds,
        "rates": [round(r, 1) for r in rates]
    })

@app.route("/compare")
def compare():
    return jsonify(compare_with_rsa())

if __name__ == "__main__":
    app.run(debug=False)