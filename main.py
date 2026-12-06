from src.lwe import keygen, encrypt_bit, decrypt_bit, encrypt_message, decrypt_message, Q
from src.utils import text_to_bits, bits_to_text

public_key, secret_key = keygen()
A, b = public_key
print("Step 1: Key generation")
print("  Public matrix A shape:", A.shape)
print("  Secret key s (first 5 values):", secret_key[:5])

print("\nStep 2: Encrypt one bit")
for bit in (0, 1):
    u, v = encrypt_bit(public_key, bit)
    d = (v - u @ secret_key) % Q
    print(f"  bit={bit} -> v={v}, leftover d={d} (near 0 = bit 0, near {Q // 2} = bit 1)")
    print("  decrypted:", decrypt_bit(secret_key, (u, v)))

print("\nStep 3: Encrypt a text message")
message = "Hello PQC"
bits = text_to_bits(message)
print("  Message:", message)
print("  Bits (first 16):", bits[:16])
cipher = encrypt_message(public_key, bits)
print("  Ciphertext pairs:", len(cipher))
print("  Decrypted:", bits_to_text(decrypt_message(secret_key, cipher)))