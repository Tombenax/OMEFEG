from Entity import Entity
from allBlocks import PLAYER_TEX
from TextBox import TextBox

class NPC(Entity):
    def __init__(self, pos, script_name):

        self.last_opened = False
        self.textbox = TextBox("Hi Stranger, welcome to OMEFEG, it's my birth town.")

        super().__init__("assets/models/player.obj", pos, PLAYER_TEX, script_name)

    def update(self, dt, player, world):
        return super().update(dt, player, world)