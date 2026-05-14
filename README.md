🔐 SecureChat — End-to-End Encrypted Messaging
A Python-based peer-to-peer encrypted chat application demonstrating real-world cryptographic concepts including RSA key exchange, AES-CBC encryption, and HMAC message authentication. Includes a built-in MITM attack simulator for educational purposes.

📁 Project Structure
.
├── server.py       # Relay server (key exchange + optional MITM simulator)
├── client1.py      # Chat client 1 (initiates AES key, encrypts & sends)
├── client2.py      # Chat client 2 (receives & decrypts AES key via RSA)
└── README.md

🔒 How It Works
Handshake (Key Exchange)

Both clients generate RSA key pairs (512-bit primes).
The server swaps their public keys.
Client 1 generates a random 16-byte AES session key and encrypts it with Client 2's RSA public key.
Client 2 decrypts the AES key using its RSA private key.
Both clients now share the same AES session key — the server never sees it.

Message Exchange

Every message is encrypted with AES-256-CBC using a random IV per message.
A SHA-256 HMAC is prepended to each packet for integrity verification.
If a message is tampered with in transit, the HMAC check fails and a [SECURITY ALERT] is raised.

Architecture
Client 1  ──────────────────────────────────────────  Client 2
   │   RSA pub key exchange (via server relay)    │
   │   AES key (RSA-encrypted) ──────────────────►│
   │                                               │
   │◄────── AES+CBC encrypted, HMAC-signed msgs ──►│
                          │
                       Server
                  (relay only, cannot
                   decrypt messages)

⚙️ Requirements

Python 3.7+
pycryptodome

Install dependencies:
bashpip install pycryptodome

🚀 Getting Started
Open three separate terminals and run in this order:
Terminal 1 — Start the server:
bashpython server.py
Choose a mode when prompted:

1 — Normal secure chat
2 — MITM simulator (tampers with messages to trigger HMAC alerts)

Terminal 2 — Start Client 1:
bashpython client1.py
Terminal 3 — Start Client 2:
bashpython client2.py
Once both clients connect, the handshake completes automatically and you can begin chatting.

🧪 MITM Simulator (Mode 2)
When the server is started in Mode 2, it flips a bit in intercepted messages. This causes the HMAC verification on the receiving client to fail, triggering:
[SECURITY ALERT]: HMAC Verification Failed! (Data tampered)
This demonstrates how HMAC protects message integrity and how tampered ciphertext is detected before decryption.

🛡️ Security Features
FeatureImplementationKey ExchangeRSA (512-bit primes)Session EncryptionAES-CBC with random IV per messageIntegrity CheckHMAC-SHA256Forward SecrecyNew AES key generated per sessionTamper DetectionHMAC mismatch raises security alert

Note: 512-bit RSA is used here for demonstration speed. Production systems should use 2048-bit or 4096-bit RSA (or preferably elliptic-curve Diffie-Hellman).


⚠️ Disclaimer
This project is intended for educational purposes only. It demonstrates cryptographic concepts in a simplified environment. It is not production-ready — do not use it to transmit sensitive information.

📄 License
MIT License — free to use, modify, and distribute.
