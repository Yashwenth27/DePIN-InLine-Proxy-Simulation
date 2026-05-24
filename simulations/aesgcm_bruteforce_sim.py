import time
import string
import random
import itertools
import pandas as pd
import matplotlib.pyplot as plt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

def random_password(length):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def encrypt_decrypt_time(password_length, n_trials=5):
    times = []
    for _ in range(n_trials):
        key = AESGCM.generate_key(bit_length=128)
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        password = random_password(password_length).encode()
        data = b"secret data"
        # Encrypt
        t1 = time.perf_counter()
        ct = aesgcm.encrypt(nonce, data, password)
        # Decrypt
        pt = aesgcm.decrypt(nonce, ct, password)
        t2 = time.perf_counter()
        times.append(t2 - t1)
    return sum(times) / n_trials

def brute_force_aesgcm(password, charset):
    key = AESGCM.generate_key(bit_length=128)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    data = b"secret data"
    ct = aesgcm.encrypt(nonce, data, password.encode())
    attempts = 0
    found = False
    for guess in itertools.product(charset, repeat=len(password)):
        guess_pw = ''.join(guess).encode()
        attempts += 1
        try:
            pt = aesgcm.decrypt(nonce, ct, guess_pw)
            if pt == data:
                found = True
                break
        except Exception:
            continue
    return found, attempts

def plot_encrypt_decrypt_times():
    lengths = list(range(4, 17))
    times = [encrypt_decrypt_time(l) for l in lengths]
    plt.figure(figsize=(8,5))
    plt.plot(lengths, [t*1000 for t in times], marker='o')
    plt.xlabel('Password Length (chars)')
    plt.ylabel('Avg Encrypt+Decrypt Time (ms)')
    plt.title('AES-GCM Encrypt+Decrypt Time vs Password Length')
    plt.grid(True)
    plt.savefig('simulations/figures/aesgcm_encdec_time_vs_pwlen.png')
    plt.close()
    print('[✓] AES-GCM timing plot saved.')

def run_brute_force_demo():
    charset = string.ascii_lowercase
    pw = random_password(4)
    found, attempts = brute_force_aesgcm(pw, charset)
    print(f"Brute-forced 4-char password: {pw}, found={found}, attempts={attempts}")
    # For paper: show that attempts grow exponentially with length (not feasible >5)

if __name__ == "__main__":
    os.makedirs('simulations/figures', exist_ok=True)
    plot_encrypt_decrypt_times()
    run_brute_force_demo()
