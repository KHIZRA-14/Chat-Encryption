import socket
import threading
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import base64
import datetime

# Server Config
HOST = "127.0.0.1"
PORT = 5555

# Pre-shared key (32 bytes = AES-256)
KEY = b'12345678901234567890123456789012'

clients = []


# AES Encrypt
def encrypt(msg):
    iv = os.urandom(16)

    cipher = Cipher(
        algorithms.AES(KEY),
        modes.CBC(iv),
        backend=default_backend()
    )

    encryptor = cipher.encryptor()

    padding = 16 - len(msg) % 16
    msg += chr(padding) * padding

    encrypted = encryptor.update(msg.encode()) + encryptor.finalize()

    return base64.b64encode(iv + encrypted)


# AES Decrypt
def decrypt(data):
    data = base64.b64decode(data)

    iv = data[:16]
    encrypted = data[16:]

    cipher = Cipher(
        algorithms.AES(KEY),
        modes.CBC(iv),
        backend=default_backend()
    )

    decryptor = cipher.decryptor()

    msg = decryptor.update(encrypted) + decryptor.finalize()

    padding = msg[-1]
    return msg[:-padding].decode()


# Log messages
def log_message(message):
    with open("chat_log.txt", "a") as f:
        time = datetime.datetime.now()
        f.write(f"[{time}] {message}\n")


# Broadcast
def broadcast(message, sender):
    for client in clients:
        if client != sender:
            client.send(message)


# Handle Client
def handle_client(client, addr):
    print(f"[+] Connected: {addr}")

    while True:
        try:
            data = client.recv(1024)

            if not data:
                break

            msg = decrypt(data)

            print(f"{addr}: {msg}")

            log_message(f"{addr}: {msg}")

            encrypted = encrypt(msg)

            broadcast(encrypted, client)

        except:
            break

    clients.remove(client)
    client.close()
    print(f"[-] Disconnected: {addr}")


# Main Server
def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.bind((HOST, PORT))
    server.listen()

    print("[SERVER STARTED]")

    while True:
        client, addr = server.accept()

        clients.append(client)

        thread = threading.Thread(
            target=handle_client,
            args=(client, addr)
        )

        thread.start()


if __name__ == "__main__":
    main()