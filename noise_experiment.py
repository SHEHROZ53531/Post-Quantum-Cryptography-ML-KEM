import numpy as np
import matplotlib
matplotlib.use("Agg")          # save the graph to a file
import matplotlib.pyplot as plt
from src.lwe import keygen, encrypt_bit, decrypt_bit

bounds = [1, 5, 20, 50, 100, 150, 200, 300, 500]
trials = 1000
rates = []

print("noise bound | wrong bits | error rate")
for B in bounds:
    public_key, secret_key = keygen(noise_bound=B)
    wrong = 0
    for _ in range(trials):
        bit = np.random.randint(0, 2)
        cipher = encrypt_bit(public_key, bit)
        if decrypt_bit(secret_key, cipher) != bit:
            wrong += 1
    rate = wrong / trials * 100
    rates.append(rate)
    print(f"{B:11d} | {wrong:10d} | {rate:.1f}%")

plt.plot(bounds, rates, marker="o")
plt.xlabel("Noise bound")
plt.ylabel("Decryption error rate (%)")
plt.title("Effect of noise size on decryption")
plt.grid(True)
plt.savefig("noise_graph.png")
print("Graph saved as noise_graph.png")