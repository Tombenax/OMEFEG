import threading
import tkinter as tk
import socket
import json
import ssl

import requests

import os

#use SSL to encrypt server

context = ssl.SSLContext(
    ssl.PROTOCOL_TLS_SERVER
)

context.load_cert_chain(
    "server.crt",
    "server.key"
)

class Player:
    def __init__(self, username, idx):
        self.username = username
        self.id = idx

    def set(self, pos, yaw, pitch):
        self.pos = pos
        self.yaw = yaw
        self.pitch = pitch
    
    def get(self):
        return {
            "id": self.id,
            "username": self.username,
            "pos": self.pos,
            "yaw": self.yaw,
            "pitch": self.pitch
        }

MAXPLAYERS = 10

IDS = set(range(MAXPLAYERS))

players:dict[int, Player] = {}

th_lock = threading.Lock()

BASEPATH = os.path.dirname(os.path.abspath(__file__))

with open(BASEPATH+"/banned.txt", "r") as f:
    lines = f.readlines()

BAN = [line.strip() for line in lines]

def send_data(client:socket.socket, data:dict):
    client.send(
        json.dumps(data)
        .encode()
    )

def recive_data(client:socket.socket):
    return json.loads(client.recv(4096).decode())

def ban_uuid(uuid:str):
    global BAN

    BAN.append(uuid)

    with open(BASEPATH+"/banned.txt", "a") as f:
        f.write(uuid)


def handle_client(client:socket.socket):

    global players, IDS, BAN

    with th_lock:
        my_idx = IDS.pop()
    
    print("Client connected with ID:", my_idx)

    data = recive_data(client)

    print("Username:", data["username"])

    if data["access_token"] is not None:

        server_response = requests.post(
            f"https://Tombenax.pythonanywhere.com/api/login/github",

            json={
                "access_token":
                    data["access_token"]
            },

            timeout=10
        )

        verify = server_response.json()

        with th_lock:
            if verify.get("uuid") in BAN:
                send_data(client, {"status":"ban"})

        if verify.get("account_status") != "enabled" or \
           verify.get("status") != "status" or \
           verify.get("username") != data["username"]:
            print("Account not valid!!!!, data may be forged!!!")
            print("Banning UUID...")

            with th_lock:
                ban_uuid(verify.get("uuid"))

            send_data(client, {"status":"ban"})

    else:
        print("Player is guest")

    send_data(client, {"status":"ok"})

    my_player = Player(data["username"], my_idx)

    while True:
        try:
            data = recive_data(client)

            if data.get("content") == "disconnect": break

            with th_lock:
                my_player.set(data["pos"], data["yaw"], data["pitch"])
                players[my_idx] = my_player
                players_data = [player.get() for player in players.values()]

            send_data(client, {"status":"ok", "content":players_data, "client_id":my_idx})

        except Exception as e:
            print("Error:")
            print(e)

            break

    print("Client with ID", my_idx, "disconnected")

    with th_lock:
        IDS.add(my_idx)

    with th_lock:
        players.pop(my_idx)


PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind(('0.0.0.0', PORT))

server = context.wrap_socket(
    server,
    server_side=True
)

server.listen()

while True:
    client, address = server.accept()

    thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
    thread.start()
"""
players[0] = Player("OMEFEG", 0)
players[0].set([0, 1, 2], 10, 20)

players[1] = Player("OMEFEG1", 1)
players[1].set([3, 4, 5], 30, 40)

players[2] = Player("OMEFEG2", 2)
players[2].set([6, 7, 8], 50, 60)

root = tk.Tk("OMEFEG SERVER INTRFACE")

root.geometry("500x500")

info = tk.Label(text="Flick a player to how info!")
info.place(x=500, y=0)

for idx, player in enumerate(players.values()):
    b1 = tk.Button(root, text=player.get()["username"])
    b1.place(x=0, y=idx*27)

root.mainloop()

"""