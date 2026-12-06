import numpy as np

from Chunk import Chunk
import os
import random as _random
import sys
import time
from queue import Empty, Queue

from utils import get_block

import json

from perlineNoise import PerlinNoiseFactory

# True on PC, False on Android phones. Override with OMEFEG_DESKTOP=0/1.
DESKTOP = os.environ.get("OMEFEG_DESKTOP")
if DESKTOP is None:
    DESKTOP = not hasattr(sys, "getandroidapilevel")
else:
    DESKTOP = DESKTOP == "1"

VR = True if os.environ.get("VR") == "1" else False

if DESKTOP:
    if not VR:
        from Render import *
    else:
        from VRRender import *
else:
    from MobileRender import *

from allBlocks import *
from lists import *
from Number import Number
from Vec3 import Vec3
from collections.abc import Sequence

import threading

MIN_WORLD_Y = -64
_ADJACENT_NEIGHBOUR_OFFSETS = (
    (-1, 0, 0), (1, 0, 0), (0, -1, 0),
    (0, 1, 0), (0, 0, -1), (0, 0, 1),
)
_PLAYER_NEIGHBOUR_OFFSETS = tuple(
    (dx, dy, dz)
    for dy in (-1, 0, 1)
    for dx in (-1, 0, 1)
    for dz in (-1, 0, 1)
)


import math

def cube_points(center:Vec3 | Sequence[Number], lenght, size=1, gap=0.8, x=None, y=None, z=None, chunk_size=10, rotation=False):
    """
    lenght is from center to side
    """

    blocks_pos = []

    x = int(x)
    y = int(y)
    z = int(z)

    if ((center.z-lenght <= z and center.z+lenght >= z+chunk_size) and (center.x-lenght <= x and center.x+lenght >= x+chunk_size) and (y == center.y+lenght)):
        for ofx in range(x, x + chunk_size):
            for ofz in range(z, z + chunk_size):
                blocks_pos.append((Vec3(ofx,
                                        center.y+lenght,
                                        ofz), Vec3(0, 0, 0)))

    elif ((center.z-lenght <= z and center.z+lenght >= z+chunk_size) and (center.x-lenght <= x and center.x+lenght >= x+chunk_size) and (y == center.y-lenght)):
        for ofx in range(x, x + chunk_size):
            for ofz in range(z, z + chunk_size):
                blocks_pos.append((Vec3(ofx,
                                        center.y-lenght,
                                        ofz), Vec3(180, 0, 0)))

    elif ((center.y-lenght <= y and center.y+lenght >= y+chunk_size) and (center.x-lenght <= x and center.x+lenght >= x+chunk_size) and (z == center.z+lenght)):
        for ofx in range(x, x + chunk_size):
            for ofy in range(y, y + chunk_size):
                blocks_pos.append((Vec3(ofx,
                                        ofy,
                                        center.z+lenght), Vec3(-90, 0, 0)))

    elif ((center.y-lenght <= y and center.y+lenght >= y+chunk_size) and (center.x-lenght <= x and center.x+lenght >= x+chunk_size) and (z == center.z-lenght)):
        for ofx in range(x, x + chunk_size):
            for ofy in range(y, y + chunk_size):
                blocks_pos.append((Vec3(ofx,
                                        ofy,
                                        center.z-lenght), Vec3(90, 0, 0)))

    elif ((center.y-lenght <= y and center.y+lenght >= y+chunk_size) and (center.z-lenght <= z and center.z+lenght >= z+chunk_size) and (x == center.x+lenght)):
        for ofz in range(z, z + chunk_size):
            for ofy in range(y, y + chunk_size):
                blocks_pos.append((Vec3(center.x+lenght,
                                        ofy,
                                        ofz), Vec3(0, 0, -90)))

    elif ((center.y-lenght <= y and center.y+lenght >= y+chunk_size) and (center.z-lenght <= z and center.z+lenght >= z+chunk_size) and (x == center.x-lenght)):
        for ofz in range(z, z + chunk_size):
            for ofy in range(y, y + chunk_size):
                blocks_pos.append((Vec3(center.x-lenght,
                                        ofy,
                                        ofz), Vec3(0, 0, 90)))


    return blocks_pos if blocks_pos else None

BENCH_MODEL = load_obj("assets/models/bench.obj")

class World:
    def __init__(self, render, radius, origin:Vec3 | Sequence[Number], render_radious=100):
        self.render = render
        self.blocks = BlocksList()
        self.seed = _random.randint(0, 18_446_744_073_709_551_616)
        self.heightmap = PerlinNoiseFactory(self.seed, 1)
        self.update_queue = Queue()
        self.last_update_time = time.time()
        self.UPDATE_INTERVAL = 0.2
        self.model = Model(renderer=render)
        self.model.add_model(vertices=CUBE_MODEL_INFO[0], indices=CUBE_MODEL_INFO[1], identifier="block")
        self.model.add_model(vertices=BENCH_MODEL[0], indices=BENCH_MODEL[1], identifier="bench")
        self.generated_chunks = set()
        self.origin = origin.copy() if isinstance(origin, Vec3) else Vec3(*origin)
        self.radius = radius
        self.diameter = radius * 2
        self._am_i_generating_chunk = False
        self.sphere = None
        self.lock = threading.Lock()
        self.thig_dict_to_return = {"result":None}

        self.generate_chunk_queue = Queue()
        
        self.render_radious = render_radious

        self.generate_all_chunks = False

        self.can_generate_any_chunks = True

        self.last_xyz = None

        self._last_idx = None

        self._STRUCTURES = {}

        self.th = None

        if self.generate_all_chunks:
            self.generate_entire_world()


    
    def get_neighbours(self, block_pos:Vec3 | Sequence[Number], player:bool=False):
        if isinstance(block_pos, Vec3):
            x, y, z = block_pos.xyz
        else:
            x, y, z = block_pos
        positions_blocks = self.blocks.positions_blocks
        offsets = _PLAYER_NEIGHBOUR_OFFSETS if player else _ADJACENT_NEIGHBOUR_OFFSETS
        neighbours = {}
        for dx, dy, dz in offsets:
            neighbour_pos = (x + dx, y + dy, z + dz)
            neighbours[neighbour_pos] = positions_blocks.get(neighbour_pos)
        return neighbours

    @staticmethod
    def _block_key(position):
        return tuple(int(round(float(value))) for value in position)

    def place_block(self, block: Block, rotation=[0, 0, 0]):

        if block is None: return

        self.blocks.add(block)
        self.update_queue.put(block.update(self.get_neighbours(block.position)))
        self.model.add_instances(
            [block.position], [block.texture], block.model, [tuple(rotation)]
        )

    def place_blocks(self, pos, tex, rotations=[[0, 0, 0]]):
        rotations = list(rotations)
        things = {}
        for index, (pos_, tex_) in enumerate(zip(pos, tex)):
            block = get_block(tex_, pos_)
            self.blocks.add(block)
            self.update_queue.put(block.update(self.get_neighbours(block.position)))
            rotation = tuple(rotations[index] if index < len(rotations) else (0, 0, 0))
            model = block.model

            if things.get(model) is None: things[model] = [[], [], []]

            things[model][0].append(block.position)
            things[model][1].append(block.texture)
            things[model][2].append(rotation)

        """
        output = {}

        for model, position in zip(models, pos):
            if model not in output:
                output[model] = []

            output[model].append(position)
        
        """

        if things:
            for model, (pos, tex, rot) in things.items():
                self.model.add_instances(
                    pos, tex, model, rot
                )

    def place_blocks_blocks(self, blocks, rotations=[[0, 0, 0]], return_updates=False, model="block"):
        blocks = list(blocks)
        rotations = list(rotations)
        self.blocks.extend(blocks)

        pos, tex, up = [], [], []
        block_positions, block_textures, block_rotations = [], [], []

        for index, block in enumerate(blocks):
            if not return_updates:
                self.update_queue.put(block.update(self.get_neighbours(block.position)))
            else:
                up.append(block.update(self.get_neighbours(block.position)))

            pos.append(block.position)
            tex.append(block.texture)
            rotation = tuple(rotations[index] if index < len(rotations) else (0, 0, 0))
            block_positions.append(block.position)
            block_textures.append(block.texture)
            block_rotations.append(rotation)

        if block_positions:
            self.model.add_instances(
                block_positions, block_textures, model, block_rotations
            )
        if return_updates: return up

    def update(self):
        curr_time = time.time()
        if curr_time - self.last_update_time >= self.UPDATE_INTERVAL:
            self.last_update_time = curr_time

            updates = []

            while not self.update_queue.qsize() == 0:
                new_block:Block = self.update_queue.get()

                if new_block is not None:
                    updates.extend(self.place_blocks_blocks(new_block, return_updates=True))

            for update in updates: self.update_queue.put(update)

    
    def destroy_block(self, block: Block, model="block"):
        if block.proprieties["breakable"]:
            self.blocks.remove(block)
            self.model.remove_instances([block.position], model_identifier=model)

    def load_structure(self, name:str):

        if a := self._STRUCTURES.get(name):
            return a

        else:

            with open("worldgeneration/structures/"+name) as f:
                structure = json.load(f)

            self._STRUCTURES[name] = structure["blocks"]

        return structure["blocks"]




    def _generate_chunk_thread(self, x, y, z):

        self.generated_chunks.add((x, y, z))

        sphere = cube_points(self.origin, self.radius, x=x, y=y, z=z, gap=1, rotation=False)

        positions = []
        rotations = []
        textures = []

        rem = Vec3(0, 1, 0)

        if sphere:
            arr = np.array(sphere)

            positions.extend(arr[:, 0])
            rotations.extend(arr[:, 1])
            textures = [GRASS] * len(arr)

            #stone_arr = [STONE] * len(arr)

            #positions.extend(arr[:, 0] - rem)
            #rotations.extend(arr[:, 1] - rem)
            #textures.extend(stone_arr)


            #positions.extend(arr[:, 0] - rem*2)
            #rotations.extend(arr[:, 1] - rem*2)
            #textures.extend([UNBREKABLE] * len(arr))
            
            blocks = self.load_structure("oak_medium_tree.json")

            blocks_arr = np.asarray(blocks)

            positions.extend(blocks_arr[:, [0, 1, 2]].astype(np.int64)+[x+5, y+1, z+5])
            rotations.extend([[0, 0, 0]] * len(blocks_arr))
            textures.extend(blocks_arr[:, 3])

            gen_temple = random.random()

            if gen_temple >= 0.99:

                blocks = self.load_structure("temple.json")

                blocks_arr = np.asarray(blocks)

                positions.extend(blocks_arr[:, [0, 1, 2]].astype(np.int64)+[x+10, y+1, z+10])
                rotations.extend([[0, 0, 0]] * len(blocks_arr))
                textures.extend(blocks_arr[:, 3])

                blocks = self.load_structure("benchStructure.json")

                blocks_arr = np.asarray(blocks)

                positions.extend(blocks_arr[:, [0, 1, 2]].astype(np.int64)+[x+14, y+1, z+10])
                rotations.extend([[0, 0, 0]] * len(blocks_arr))
                textures.extend(blocks_arr[:, 3])

        self.generate_chunk_queue.put((positions, rotations, textures))

    def generate_entire_world(self):

        self.can_generate_any_chunks = False

        sphere = all_sphere_points(self.origin, self.radius, gap=1, rotation=True)
        self.sphere = sphere

        print("Gnratd al of the sphere")

        if self.sphere:
            positions = [position for position, _rotation in self.sphere]
            textures = [GRASS] * len(positions)
            rotations = [rotation for _position, rotation in self.sphere]

            self.place_blocks(positions, textures, rotations)

            self.sphere = None

    def place_chunks(self):
        try:
            sphere = self.generate_chunk_queue.get_nowait()
        except Empty:
            return

        positions = sphere[0]
        rotations = sphere[1]
        textures = sphere[2]

        self.place_blocks(positions, textures, rotations)

    def generate_chunk(self, x, y, z):
        if (x, y, z) in self.generated_chunks and self.can_generate_any_chunks: return

        self.generating_thread = threading.Thread(target=self._generate_chunk_thread, args=(x, y, z), daemon=True)
        self.generating_thread.start()

    
    def get_block_y_at(self, x, z):
        return 1

    def place_chunks_step(self, thig_dict_to_return):

        try:
            sphere = self.generate_chunk_queue.get_nowait()
        except Empty:
            return

        pos = sphere[0]
        rotations = sphere[1]
        tex = sphere[2]


        rotations = list(rotations)
        things = {}
        for index, (pos_, tex_) in enumerate(zip(pos, tex)):
            block = get_block(tex_, pos_)
            if block is None: continue
            self.blocks.add(block)
            self.update_queue.put(block.update(self.get_neighbours(block.position)))
            rotation = tuple(rotations[index] if index < len(rotations) else (0, 0, 0))
            model = block.model

            if things.get(model) is None: things[model] = [[], [], []]

            things[model][0].append(block.position)
            things[model][1].append(block.texture)
            things[model][2].append(rotation)


        thig_dict_to_return["result"] = things
        


    def render_blocks(self):

        if (self.th is None or not self.th.is_alive()) and self.thig_dict_to_return["result"] is None:
            self.th = threading.Thread(target=self.place_chunks_step, args=(self.thig_dict_to_return,), daemon=True)
            self.th.start()

        if self.thig_dict_to_return["result"] is not None:
            for model, (pos, tex, rot) in self.thig_dict_to_return["result"].items():
                self.model.add_instances(
                    pos, tex, model, rot
                )

            self.thig_dict_to_return["result"] = None

        model:InstancedModel = self.model.instanedmodels["block"]

        cam = getattr(self.render, "CAMERA", None)
        if cam is None:
            cam = getattr(self.render, "camera", None)
        if cam is None:
            if len(model.instances):
                self.model.render()
            return

        try:
            cam_pos = cam.position
        except Exception:
            if len(model.instances):
                self.model.render()
            print("Exception at 411 in World.py")
            return

        if len(model.instances) and (
            self.last_xyz is None
            or np.abs(np.asarray(cam_pos) - np.asarray(self.last_xyz)).sum() >= 20.0
        ):

            self.last_xyz = cam_pos.copy()

            # Get X/Z position from every 4x4 matrix
            points = model.instances[:, 3, [0, 2]]

            # Camera X/Z
            cam_xz = np.asarray(cam_pos)[[0, 2]]

            # Squared distance from camera
            dist_sq = np.sum((points - cam_xz) ** 2, axis=1)

            # Boolean mask
            inside = dist_sq <= self.render_radious ** 2

            # Get the actual matrices
            model.active_instances = model.instances[inside]

            model.active_tex_insta = model.tex_insta[inside]

            model._upload()

        model.render()

        #if len(model.instances):
        #    self.model.render()

    
    def get_block_at(self, position:Vec3 | Sequence[Number]):
        return self.blocks.positions_blocks.get(tuple(np.round(position.xyz)), None)

    def get_important_collisions(self, player_position:Vec3) -> set[tuple]:
        neighbours = self.get_neighbours(player_position.round(), player=True)
        return {position for position, block in neighbours.items() if block is not None}

    def get_neighbours_extened_in_circle(self, pos:Vec3, radius) -> set[tuple]:
        res = set()
        radius = abs(radius)
        radius_squared = radius * radius
        min_x = math.floor(pos.x - radius)
        max_x = math.floor(pos.x + radius)
        min_z = math.floor(pos.z - radius)
        max_z = math.floor(pos.z + radius)
        positions_by_xz = self.blocks.positions_by_xz

        for x in range(min_x, max_x + 1):
            for z in range(min_z, max_z + 1):
                for position in positions_by_xz.get((x, z), ()):
                    dx = position[0] - pos.x
                    dz = position[2] - pos.z
                    if dx * dx + dz * dz <= radius_squared:
                        res.add(position)
        return res
        
        