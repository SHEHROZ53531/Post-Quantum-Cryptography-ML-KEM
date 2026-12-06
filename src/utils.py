import numpy as np

# turn text into a list of bits
def text_to_bits(text):
    bits = []
    for byte in text.encode("utf-8"):
        for i in range(8):
            bits.append((byte >> (7 - i)) & 1)
    return bits

# turn a list of bits back into text
def bits_to_text(bits):
    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        data.append(byte)
    return data.decode("utf-8", errors="replace")

# random noise in the range -bound ... +bound
def small_noise(size, bound=1):
    return np.random.randint(-bound, bound + 1, size=size)