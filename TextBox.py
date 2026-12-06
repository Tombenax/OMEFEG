from Render import HUDText
from Vec3 import Vec3
from Render import WIDTH, HEIGHT

class TextBox:
    def __init__(self, text:str):
        self.text = text
        self.hud = HUDText(render = render) #render is in builtins

        self.hud.add_texts([self.text], [[WIDTH/2, HEIGHT-70]], ["txt"])

        self._show = False

    def show(self):
        self._show = True

    def hide(self):
        self._show = False

    def render(self):
        if self._show: self.hud.render()