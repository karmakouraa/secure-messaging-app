import socket, threading, os, hmac, hashlib, random, math
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Util.number import getPrime

HOST, PORT = "localhost", 10000

# ---------- Crypto helpers ----------

def aes_encrypt(text, key):
    iv = os.urandom(16)
    return iv + AES.new(key, AES.MODE_CBC, iv).encrypt(pad(text.encode(), 16))

def aes_decrypt(data, key):
    return unpad(AES.new(key, AES.MODE_CBC, data[:16]).decrypt(data[16:]), 16).decode()

def pack(plaintext, key):
    ct = aes_encrypt(plaintext, key)
    return hmac.new(key, ct, hashlib.sha256).digest() + ct

def unpack(package, key):
    if len(package) < 32:
        return None, "Package too small"
    sig, ct = package[:32], package[32:]
    if hmac.compare_digest(hmac.new(key, ct, hashlib.sha256).digest(), sig):
        return aes_decrypt(ct, key), None
    return None, "HMAC Verification Failed! (Data tampered)"

def gen_rsa_keys():
    p, q = getPrime(512), getPrime(512)
    n = p * q
    phi = (p - 1) * (q - 1)
    e = next(e for e in (random.randint(2, n - 1) for _ in iter(int, 1)) if math.gcd(e, phi) == 1)
    return (pow(e, -1, phi), n), (e, n)   # (private, public)

def rsa_decrypt(cipher, d, n):
    m = pow(cipher, d, n)
    return m.to_bytes((m.bit_length() + 7) // 8, 'big').zfill(16)[-16:]

# ---------- Handshake ----------

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

priv, pub = gen_rsa_keys()
client.send(f"{pub[0]}:{pub[1]}".encode())

e1, n1 = map(int, client.recv(1024).decode().split(":"))

AES_KEY = rsa_decrypt(int(client.recv(1024).decode()), priv[0], priv[1])

print(f"Handshake complete. Received Session Key: {AES_KEY}")

# ---------- Chat threads ----------

def receive():
    while True:
        try:
            pkg = client.recv(2048)
            if pkg:
                msg, err = unpack(pkg, AES_KEY)
                print("Friend (Verified):", msg) if msg else print(f"\n[SECURITY ALERT]: {err}")
        except Exception as e:
            print(f"\n[RECEIVE ERROR]: {e}"); break

def send():
    while True:
        client.send(pack(input(""), AES_KEY))

threading.Thread(target=receive, daemon=True).start()
threading.Thread(target=send, daemon=True).start()
threading.Event().wait()   # keep main thread alive
