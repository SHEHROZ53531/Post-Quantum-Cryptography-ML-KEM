import io
import base64
import time
import numpy as np
import matplotlib
matplotlib.use("Agg")          # draw without opening a window
import matplotlib.pyplot as plt
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from src.lwe import keygen, encrypt_bit, decrypt_bit, encrypt_message, decrypt_message, N, M
from src.utils import text_to_bits, bits_to_text

BYTES_PER_NUMBER = 2   # each number (below 3329) fits in 2 bytes

# try different noise sizes and count wrong bits
def noise_experiment(bounds=(1, 5, 20, 50, 100, 150, 200, 300, 500), trials=300):
    rates = []
    for B in bounds:
        public_key, secret_key = keygen(noise_bound=B)
        wrong = 0
        for _ in range(trials):
            bit = np.random.randint(0, 2)
            if decrypt_bit(secret_key, encrypt_bit(public_key, bit)) != bit:
                wrong += 1
        rates.append(wrong / trials * 100)
    return list(bounds), rates

# draw the graph and return it as text so the browser can show it
def noise_graph_png(bounds, rates):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(bounds, rates, marker="o")
    ax.set_xlabel("Noise bound")
    ax.set_ylabel("Decryption error rate (%)")
    ax.set_title("Effect of noise size on decryption")
    ax.grid(True)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode()

# run a function a few times, return average time in ms and the last result
def timer(func, repeats=5):
    start = time.perf_counter()
    for _ in range(repeats):
        result = func()
    return (time.perf_counter() - start) / repeats * 1000, result

# measure size and speed of our LWE and compare with RSA-2048
def compare_with_rsa(message="Archive record 2026"):
    data = message.encode()
    bits = text_to_bits(message)

    # our LWE
    t_key, (pk, sk) = timer(keygen)
    t_enc, cipher = timer(lambda: encrypt_message(pk, bits))
    t_dec, out = timer(lambda: decrypt_message(sk, cipher))
    lwe_pub = (M * N + M) * BYTES_PER_NUMBER
    lwe_ct = len(bits) * (N + 1) * BYTES_PER_NUMBER

    # RSA (library, only for comparison)
    t_rkey, private = timer(
        lambda: rsa.generate_private_key(public_exponent=65537, key_size=2048), repeats=3)
    public = private.public_key()
    oaep = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(), label=None)
    t_renc, rsa_ct = timer(lambda: public.encrypt(data, oaep))
    t_rdec, _ = timer(lambda: private.decrypt(rsa_ct, oaep))
    rsa_pub = public.public_numbers().n.bit_length() // 8

    rows = [
        ["Public key (bytes)", lwe_pub, rsa_pub],
        ["Ciphertext (bytes)", lwe_ct, len(rsa_ct)],
        ["Key generation (ms)", round(t_key, 2), round(t_rkey, 2)],
        ["Encryption (ms)", round(t_enc, 2), round(t_renc, 2)],
        ["Decryption (ms)", round(t_dec, 2), round(t_rdec, 2)],
    ]
    return {
        "message": message,
        "message_bytes": len(data),
        "rows": rows,
        "expansion": round(lwe_ct / len(data))
    }