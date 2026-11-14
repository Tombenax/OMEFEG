from Player import Player
from network import Network

net = None

def init_multiplayer(host, port, username):
    global net

    net = Network(host, port, username)

def update_multiplayer(player:Player):

    net.send_data({
        "pos": player.pos.tolist(),
        "yaw": player.camera.yaw,
        "pitch": player.camera.pitch
    })

    recived = net.recive_data()

    if recived["status"] != "ok": print("Server did not respond with an 'ok' status")

    return recived["content"]

def disconnect():
    net.disconnect()
