import socket
import threading
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import base64

# Server Info
HOST = "127.0.0.1"
PORT = 5555

# Same Key
KEY = b'12345678901234567890123456789012'


# Encrypt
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


# Decrypt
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


# Receive Messages
def receive():
    while True:
        try:
            data = client.recv(1024)
            msg = decrypt(data)

            print("\nFriend:", msg)
            print("You: ", end="")

        except:
            print("Disconnected")
            client.close()
            break


# Main
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

client.connect((HOST, PORT))

print("Connected to Server")

thread = threading.Thread(target=receive)
thread.start()


# Send Messages
while True:
    msg = input("You: ")

    encrypted = encrypt(msg)

    client.send(encrypted)