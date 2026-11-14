import json
import socket
from typing import Any


class Network:
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5000,
        username:str = "UNKNOWN"
    ):
        self.host = host
        self.port = port
        self.username = username

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.client.connect((self.host, self.port))   

        self.send_data({"username":self.username})
        self.recive_data()

    def send_data(self, data:dict):
        self.client.send(
            json.dumps(data)
            .encode()
        )

    def recive_data(self):
        recivd = self.client.recv(4096).decode()
        return json.loads(recivd)

    def disconnect(self):
        self.send_data({"content":"disconnect"})
        self.client.close()