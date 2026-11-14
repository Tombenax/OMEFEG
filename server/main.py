import threading
import time
import socket
import json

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
            "pos": self.pos,
            "yaw": self.yaw,
            "pitch": self.pitch
        }

MAXPLAYERS = 10

IDS = set(range(MAXPLAYERS))

players:dict[int, Player] = {}

th_lock = threading.Lock()

def send_data(client:socket.socket, data:dict):
    client.send(
        json.dumps(data)
        .encode()
    )

def recive_data(client:socket.socket):
    return json.loads(client.recv(4096).decode())

def handle_client(client:socket.socket):
    my_idx = IDS.pop()
    
    print("Client connected with ID:", my_idx)

    data = recive_data(client)

    print("Recived data:")
    print(data)

    send_data(client, {"status":"ok"})

    my_player = Player(data["username"], my_idx)

    while True:
        try:
            data = recive_data(client)

            if data.get("content") == "disconnect": break

            with th_lock:
                my_player.set(data["pos"], data["yaw"], data["pitch"])
                players[my_idx] = my_player

            c = []
            for player in players.values():
                if player != my_player:
                    c.append(player.get())

            send_data(client, {"status":"ok", "content":c})

        except ValueError as e:
            print("Error:")
            print(e)

            break

    print("Client with ID", my_idx, "disconnected")

    IDS.add(my_idx)

    with th_lock:
        players.pop(my_idx)


PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind(('0.0.0.0', PORT))

server.listen()

while True:
    client, address = server.accept()

    thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
    thread.start()