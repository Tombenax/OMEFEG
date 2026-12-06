from Vec3 import Vec3
import numpy as np
from math import radians, degrees
from World import World

def update(entity, player, world:World):
    entity.play_animation("Idle")
    yield from entity.wait(2)

    offsett = player.pos - entity.pos

    offsett2 = entity.pos - player.pos

    direction_length = np.linalg.norm(offsett2)
    if direction_length > 0:
        norm_dir = offsett2  / direction_length
        yaw = -np.arctan2(norm_dir[0]*-1, norm_dir[2]*-1) + radians(90)

        entity.set_rotation(0, degrees(yaw), 0)
    
    entity.play_animation("Walk")
    start_pos = entity.pos.copy()
    elapsed = 0

    grav = 0

    while elapsed < 6:
        elapsed += entity.dt

        progress = min(elapsed / 6, 1.0)

        target_pos = start_pos + offsett * progress

        if world.get_block_at(entity.pos - Vec3(0, 1, 0)) is None:
            grav -= 1

        if world.get_block_at(entity.pos) is not None:
            grav += 1

        target_pos.y = start_pos.y + grav

        entity.set_pos(target_pos)

        yield 0

def init(entity):
    pass