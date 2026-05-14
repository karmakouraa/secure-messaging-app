import socket
import threading

HOST = "localhost"
PORT = 10000

SERVER = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
SERVER.bind((HOST, PORT))
SERVER.listen(2)

clients = []

print("--- Secure Messaging Server ---")
print("1. Basic Conversation (Secure)")
print("2. MITM Simulator (Tamper with messages)")
choice = input("Select mode (1 or 2): ")

def handle(client):
    while True:
        try:
            message = client.recv(2048)
            if not message:
                break

            if choice == "2" and 32 < len(message) < 200:
                modified = bytearray(message)
                modified[-1] ^= 1
                message = bytes(modified)
                print("[MITM]: Message intercepted and tampered with!")

            for c in clients:
                if c != client:
                    c.send(message)
        except:
            clients.remove(client)
            client.close()
            break

print("Waiting for 2 clients...")

while len(clients) < 2:
    client, addr = SERVER.accept()
    print("Connected:", addr)
    clients.append(client)

client1, client2 = clients[0], clients[1]

# Exchange public keys
key1 = client1.recv(1024)
key2 = client2.recv(1024)
client1.send(key2)
client2.send(key1)

print("Public keys swapped. Handover complete.")

threading.Thread(target=handle, args=(client1,)).start()
threading.Thread(target=handle, args=(client2,)).start()

print("Both clients connected. Secure chat started!")
