import time
from src.lwe import keygen, encrypt_message, decrypt_message, N, M
from src.utils import text_to_bits, bits_to_text
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

message = "Archive record 2026"
data = message.encode()
bits = text_to_bits(message)
BYTES_PER_NUMBER = 2   # each number (below 3329) fits in 2 bytes

# run a function a few times, return average time in ms and the last result
def timer(func, repeats=5):
    start = time.perf_counter()
    for _ in range(repeats):
        result = func()
    avg_ms = (time.perf_counter() - start) / repeats * 1000
    return avg_ms, result

# ---------- LWE (our code) ----------
t_key, (pk, sk) = timer(keygen)
t_enc, cipher = timer(lambda: encrypt_message(pk, bits))
t_dec, out = timer(lambda: decrypt_message(sk, cipher))
assert bits_to_text(out) == message

lwe_pub = (M * N + M) * BYTES_PER_NUMBER          # matrix A + vector b
lwe_ct = len(bits) * (N + 1) * BYTES_PER_NUMBER   # (u, v) for every bit

# ---------- RSA-2048 (library, only for comparison) ----------
t_rkey, private = timer(
    lambda: rsa.generate_private_key(public_exponent=65537, key_size=2048), repeats=3)
public = private.public_key()
oaep = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(), label=None)
t_renc, rsa_ct = timer(lambda: public.encrypt(data, oaep))
t_rdec, plain = timer(lambda: private.decrypt(rsa_ct, oaep))
assert plain == data

rsa_pub = public.public_numbers().n.bit_length() // 8

# ---------- print results ----------
print(f"Message: '{message}' ({len(data)} bytes)\n")
print(f"{'':22}{'Toy LWE':>12}{'RSA-2048':>12}")
print(f"{'Public key (bytes)':22}{lwe_pub:>12}{rsa_pub:>12}")
print(f"{'Ciphertext (bytes)':22}{lwe_ct:>12}{len(rsa_ct):>12}")
print(f"{'Key generation (ms)':22}{t_key:>12.2f}{t_rkey:>12.2f}")
print(f"{'Encryption (ms)':22}{t_enc:>12.2f}{t_renc:>12.2f}")
print(f"{'Decryption (ms)':22}{t_dec:>12.2f}{t_rdec:>12.2f}")
print(f"\nLWE expansion: {lwe_ct / len(data):.0f}x bigger than the message")