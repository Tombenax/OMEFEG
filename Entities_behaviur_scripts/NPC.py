def init(*args): pass

import numpy as np
from math import degrees

def update(entity, player, world):
    offsett2 = entity.pos - player.pos

    direction_length = np.linalg.norm(offsett2)
    if direction_length > 0:
        norm_dir = offsett2  / direction_length
        yaw = -np.arctan2(norm_dir[0]*-1, norm_dir[2]*-1)

        entity.set_rotation(0, degrees(yaw), 0)

    dist = sum(abs(player.pos - entity.pos))

    interact_dist = 5

    if not entity.last_opened:
        if dist <= interact_dist:
            entity.textbox.show()
            entity.last_opened = True

    else:
        if dist > interact_dist:
            entity.textbox.hide()
            entity.last_opened = False

    entity.textbox.render()