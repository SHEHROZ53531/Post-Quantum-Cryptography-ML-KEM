import numpy as np
from src.utils import small_noise

# toy parameters
N = 16      # secret size
M = 64      # number of samples
Q = 3329    # modulus

# make public key (A, b) and secret key s
def keygen(n=N, m=M, q=Q, noise_bound=1):
    A = np.random.randint(0, q, size=(m, n))   # public random matrix
    s = np.random.randint(0, q, size=n)        # secret key
    e = small_noise(m, noise_bound)            # small noise
    b = (A @ s + e) % q                        # public vector
    return (A, b), s

# encrypt one bit
def encrypt_bit(public_key, bit, q=Q, r=None):
    A, b = public_key
    if r is None:
        r = np.random.randint(0, 2, size=len(A))   # random 0/1 subset of rows
    u = (r @ A) % q
    v = (r @ b + bit * (q // 2)) % q               # bit 1 moves v near q/2
    return u, v

# decrypt one bit
def decrypt_bit(secret_key, ciphertext, q=Q):
    u, v = ciphertext
    d = (v - u @ secret_key) % q                   # leftover = noise + bit*(q/2)
    if q // 4 < d < 3 * q // 4:
        return 1
    return 0

# encrypt / decrypt a whole list of bits
def encrypt_message(public_key, bits, q=Q):
    return [encrypt_bit(public_key, b, q) for b in bits]

def decrypt_message(secret_key, cipher_list, q=Q):
    return [decrypt_bit(secret_key, c, q) for c in cipher_list]