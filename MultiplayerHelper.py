import threading
from typing import Literal

from Player import Player
from network import Network

net = None

def init_multiplayer(host, port, username, access_token):

    #!!IMPORTANT!! ACCES TOKEN IS A PRIVATE INFORMATION, DO NOT SHOW ANYONE THIS!!! IF YOU DO, GO TO THIS LINE: 505 in OMEFEG.py

    global net

    net = Network(host, port, username, access_token)

update_multiplayer_thread = None

res = {"result": None, "idx": None}

def update_multiplayer(player:Player):
    global update_multiplayer_thread

    if update_multiplayer_thread is None or not update_multiplayer_thread.is_alive():
        update_multiplayer_thread = threading.Thread(target=_update_multiplayer, args=(player,), daemon=True)
        update_multiplayer_thread.start()

    with th_lock:
        return res["result"], res["idx"]


th_lock = threading.Lock()

def _update_multiplayer(player:Player):

    global res

    net.send_data({
        "pos": player.pos.tolist(),
        "yaw": player.camera.yaw,
        "pitch": player.camera.pitch
    })

    recived = net.recive_data()

    if recived["status"] != "ok": print("Server did not respond with an 'ok' status")

    with th_lock:
        res["result"] = recived["content"]
        res["idx"] = recived["client_id"]

def disconnect():
    net.disconnect()
