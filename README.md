# Post-Quantum Encryption (Lattice-Based Cryptography)

A from-scratch Python implementation of **Regev's Learning With Errors (LWE)** public-key encryption,
with a **Flask web interface** for live demonstration. Built for the Information Security semester
project (Complex Computing Problem) at Riphah International University, Islamabad.

> **Warning:** This is a learning project with tiny toy parameters. It is **not secure** and must
> not be used to protect real data. For real systems use the NIST standard ML-KEM (FIPS 203)
> through a reviewed library.

## Why this project

Large quantum computers could break RSA and elliptic-curve cryptography. Attackers can record
encrypted data today and decrypt it later ("harvest now, decrypt later"). The scenario is a national
archive whose records must stay secret for 30 years. Lattice-based schemes such as LWE are believed to
resist quantum attacks, but they use bigger keys and ciphertexts. This project implements the scheme,
shows how noise affects decryption, and measures the size and speed cost against RSA-2048.

## Features

- LWE key generation, bit encryption and decryption written from scratch (NumPy only for matrix math)
- Encrypts single bits and full text messages
- Adjustable noise bound to show when decryption starts to fail
- Known-value tests (hand-calculated textbook example) and round-trip tests
- Noise experiment with graph, and size/speed comparison with RSA-2048
- Web interface: encrypt, decrypt (editable ciphertext), per-bit table, noise graph, RSA comparison table

## Screenshots

Add your screenshots to a `docs/` folder and they will show here.

| Encrypt and decrypt | Noise experiment | RSA comparison |
|---|---|---|
| ![Web interface](docs/gui-home.png) | ![Noise graph](docs/noise-graph.png) | ![Comparison](docs/comparison.png) |

## Tech stack

Python 3, NumPy, Flask, matplotlib, and the `cryptography` library (used only as the RSA-2048
baseline for comparison).

## Project structure

```
post-quantum-lwe-encryption/
├── src/
│   ├── lwe.py            # core algorithm: keygen, encrypt_bit, decrypt_bit
│   ├── utils.py          # text <-> bits, noise generator
│   └── analysis.py       # noise experiment, graph, RSA comparison (for the web page)
├── tests/
│   └── test_lwe.py       # hand example + round-trip tests
├── templates/
│   └── index.html        # web page
├── static/
│   ├── style.css
│   └── script.js
├── app.py                # Flask server
├── main.py               # console demo
├── noise_experiment.py   # noise vs decryption errors (saves a graph)
├── evaluate.py           # size and speed vs RSA-2048
├── requirements.txt
└── README.md
```

## Getting started

Requires Python 3.8 or newer (tested on Ubuntu Linux).

```bash
git clone https://github.com/shehroz53531/post-quantum-lwe-encryption.git
cd post-quantum-lwe-encryption

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run everything from the project root folder.

| Task | Command |
|---|---|
| Run tests | `python3 -m tests.test_lwe` |
| Console demo | `python3 main.py` |
| Noise experiment (saves `noise_graph.png`) | `python3 noise_experiment.py` |
| Size and speed vs RSA-2048 | `python3 evaluate.py` |
| Web interface | `python3 app.py` then open http://127.0.0.1:5000 |

### Live demo steps

1. Type a message, keep the noise bound at `1`, click **Encrypt**, then **Decrypt**. The message returns and wrong bits = 0.
2. Set the noise bound to `300` and repeat. Some bits decode wrongly and the text is damaged.
3. Edit a number in the ciphertext box and decrypt again to see the plaintext change.
4. Click **Run noise experiment** and **Run comparison** for the graph and the RSA table.

## How it works

All arithmetic is modulo `q`. Parameters: `n = 16` (secret length), `m = 64` (equations), `q = 3329`.

| Step | Operation |
|---|---|
| Key generation | `s` random secret, `A` random `m x n` matrix, `e` small noise, `b = A·s + e (mod q)`. Public key `(A, b)`, secret key `s`. |
| Encrypt one bit | `r` random 0/1 vector, `u = r·A`, `v = r·b + bit·⌊q/2⌋`. Ciphertext `(u, v)`. |
| Decrypt | `d = v − u·s`. If `q/4 < d < 3q/4` the bit is 1, otherwise 0. |

Why it works: `v − u·s = r·e + bit·⌊q/2⌋`. The secret part cancels and only small noise remains.
Decryption is always correct while `m·B < q/4` (noise bound `B ≤ 12` for these parameters).

## Results (measured on my laptop, values vary between runs)

**Noise vs decryption errors** (1000 random bits per level):

| Noise bound B | 1 | 5 | 20 | 50 | 100 | 150 | 200 | 300 | 500 |
|---|---|---|---|---|---|---|---|---|---|
| Wrong bits | 0% | 0% | 0% | 0% | 0% | 0.8% | 18.3% | 26.3% | 45.4% |

**Toy LWE vs RSA-2048** (19-byte message):

| Measure | Toy LWE | RSA-2048 |
|---|---|---|
| Public key (bytes) | 2176 | 256 |
| Ciphertext (bytes) | 5168 | 256 |
| Key generation (ms) | 1.81 | 65.82 |
| Encryption (ms) | 2.28 | 0.14 |
| Decryption (ms) | 0.21 | 0.99 |

The LWE ciphertext is 272 times larger than the message: the cost of post-quantum security that the
scenario warns about.

## Limitations

- Toy parameters (`n = 16`) are far too small to be secure; real schemes use hundreds of dimensions.
- Bit-by-bit encryption is wasteful; real systems use a key-encapsulation mechanism plus AES.
- No protection against modified ciphertexts (the basic scheme is not CCA-secure).
- NumPy's random generator is not cryptographically secure, and the code is not constant-time.
- The demo server keeps the secret key in memory only for demonstration.

## References

- Regev, O. (2009). On lattices, learning with errors, random linear codes, and cryptography. *Journal of the ACM, 56*(6).
- NIST. (2024). *Module-lattice-based key-encapsulation mechanism standard* (FIPS 203).
- Bos, J., et al. (2018). CRYSTALS-Kyber: A CCA-secure module-lattice-based KEM. *IEEE EuroS&P*.

## AI tool use

An AI assistant (Claude) was used for explanations and to help draft code and documentation.
All code was run and tested by the author, who can explain it.

## Author

Shahroz Khalid, BS Computer Science, Riphah International University, Islamabad.

## License

MIT License. See `LICENSE`.
