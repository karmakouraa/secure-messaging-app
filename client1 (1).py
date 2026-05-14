import socket, threading, time, os, hmac, hashlib, random, math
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

def rsa_encrypt(msg_bytes, e, n):
    return pow(int.from_bytes(msg_bytes, 'big'), e, n)

# ---------- Handshake ----------

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

priv, pub = gen_rsa_keys()
client.send(f"{pub[0]}:{pub[1]}".encode())

time.sleep(0.1)

e2, n2 = map(int, client.recv(1024).decode().split(":"))

AES_KEY = b'1234567812345678'
client.send(str(rsa_encrypt(AES_KEY, e2, n2)).encode())

print("Handshake complete. AES Key sent to Client 2.")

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
