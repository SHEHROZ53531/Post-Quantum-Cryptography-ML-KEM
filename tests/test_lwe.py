import numpy as np
from src.lwe import encrypt_bit, decrypt_bit, keygen, encrypt_message, decrypt_message
from src.utils import text_to_bits, bits_to_text

# small example calculated by hand (textbook style)
def test_hand_example():
    q = 17
    A = np.array([[3, 5], [7, 2], [4, 9]])
    s = np.array([2, 3])
    e = np.array([1, 0, -1])
    b = (A @ s + e) % q
    assert list(b) == [5, 3, 0]

    r = np.array([1, 0, 1])
    u, v = encrypt_bit((A, b), 1, q=q, r=r)
    assert list(u) == [7, 14] and v == 13
    assert decrypt_bit(s, (u, v), q=q) == 1

    u0, v0 = encrypt_bit((A, b), 0, q=q, r=r)
    assert v0 == 5
    assert decrypt_bit(s, (u0, v0), q=q) == 0
    print("hand example: PASSED")

def test_random_bits():
    pk, sk = keygen()
    for _ in range(1000):
        bit = np.random.randint(0, 2)
        assert decrypt_bit(sk, encrypt_bit(pk, bit)) == bit
    print("1000 random bits: PASSED")

def test_text():
    pk, sk = keygen()
    msg = "National Archive 2056"
    bits = text_to_bits(msg)
    out = bits_to_text(decrypt_message(sk, encrypt_message(pk, bits)))
    assert out == msg
    print("text round trip: PASSED")

if __name__ == "__main__":
    test_hand_example()
    test_random_bits()
    test_text()