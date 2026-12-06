import json
import socket
from typing import Any
import ssl


class Network:
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5000,
        username:str = "UNKNOWN",
        access_token:str = ""
    ):
        self.host = host
        self.port = port
        self.username = username

        #use SSL to encrypt client

        context = ssl.create_default_context(
            cafile="server.crt"
        )

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.client = context.wrap_socket(
            self.client,
            server_hostname=self.host
        )

        self.client.connect((self.host, self.port))   

        self.send_data({"username":self.username, "access_token":access_token})
        self.recive_data()

    def send_data(self, data: dict):
        self.client.sendall(
            json.dumps(data).encode("utf-8")
        )

    def recive_data(self):
        recivd = self.client.recv(4096).decode("utf-8")
        return json.loads(recivd)

    def disconnect(self):
        self.send_data({
            "content": "disconnect"
        })

        self.client.close()