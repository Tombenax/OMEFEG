from collections.abc import Sequence

from Block import Block
from Vec3 import Vec3

def sum_list(list1, list2):
    return [x+y for x, y in zip(list1, list2)]


BIRCH_LEAVE = 0
BIRCH_LOG = 1
COBBLESTONE = 2
DIRT = 3
GRASS = 4
OAK_LEAVE = 5
OAK_LOG = 6
OAK_PLANKS = 7
SAND = 8
STONE = 9
WATER = 10
BACKPACK = 11
BENCH = 12
SELECTED = 13
UNBREKABLE = 14
PLAYER_TEX = 15
CAT = 16
STICK = 0
STICK_GROUP = 0
PLANK_TABLE = 0

ALL_BLOCKS = [
    BIRCH_LEAVE,
    BIRCH_LOG,
    COBBLESTONE,
    DIRT,
    GRASS,
    OAK_LEAVE,
    OAK_LOG,
    OAK_PLANKS,
    SAND,
    STONE,
    WATER,
    BACKPACK,
    BENCH,
    SELECTED,
    UNBREKABLE
]

ITEM_BIRCH_LEAVE = 0
ITEM_BIRCH_LOG = 1
ITEM_COBBLESTONE = 2
ITEM_DIRT = 3
ITEM_GRASS = 4
ITEM_OAK_LEAVE = 5
ITEM_OAK_LOG = 6
ITEM_OAK_PLANKS = 7
ITEM_SAND = 8
ITEM_STONE = 9
ITEM_WATER = 10
ITEM_BACKPACK = 11
ITEM_BENCH = 12
ITEM_STICK = 13
ITEM_STICK_GROUP = 14
ITEM_PLANK_TABLE = 15

ALL_ITEMS = [
    ITEM_BIRCH_LEAVE,
    ITEM_BIRCH_LOG,
    ITEM_COBBLESTONE,
    ITEM_DIRT,
    ITEM_GRASS,
    ITEM_OAK_LEAVE,
    ITEM_OAK_LOG,
    ITEM_OAK_PLANKS,
    ITEM_SAND,
    ITEM_STONE,
    ITEM_WATER,
    ITEM_BACKPACK,
    ITEM_BENCH,
    ITEM_STICK,
    ITEM_STICK_GROUP,
    ITEM_PLANK_TABLE
]

class Grass(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("grass", position, GRASS, {"breakable":True}, True)

class Dirt(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("dirt", position, DIRT, {"breakable":True}, True)

class Stone(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("stone", position, STONE, {"breakable":True}, True)

class Birch_Leave(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("birch_leave", position, BIRCH_LEAVE, {"breakable":True}, True)

class Birch_Log(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("birch_log", position, BIRCH_LOG, {"breakable":True}, True)

class Oak_Leave(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("oak_leave", position, OAK_LEAVE, {"breakable":True}, True)

class Oak_Log(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("oak_log", position, OAK_LOG, {"breakable":True}, True)

class Oak_Planks(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("oak_planks", position, OAK_PLANKS, {"breakable":True}, True)

class Sand(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("sand", position, SAND, {"breakable":True}, True)

MAX_WATER_LENGHT = 5

class Water(Block):
    def __init__(self, position: Vec3 | Sequence[float | int], source:bool=True, lenght:int=MAX_WATER_LENGHT):
        super().__init__("water", position, WATER, {"breakable":True}, False)
        self.source = source
        self.lenght = lenght
        self.chunk_pos = Vec3(self.position[0]//10*10, 0, self.position[2]//10*10)

    def update(self, neighbours:dict[tuple, Block]):

        updated_neighbours = []

        down = Vec3(0, -1, 0)
        summed = self.position + down
        if neighbours.get(tuple(summed)) is None:
            updated_neighbours.append(Water(summed, False, self.lenght-1))

        if self.lenght == 0:
            return
        
        self.lenght -= 1
        result = self.position + down
        if isinstance(neighbours.get(tuple(result)), Water):
            return
        elif neighbours.get(tuple(result)) is None:
            return [Water(result)]
        for offset in (Vec3(1, 0, 0), Vec3(0, 0, 1), Vec3(0, 0, -1), Vec3(-1, 0, 0)):
            summed = self.position + offset
            if neighbours.get(tuple(summed)) is None:
                updated_neighbours.append(Water(summed, False, self.lenght))

                
        return updated_neighbours


class Cobblestone(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("cobblestone", position, COBBLESTONE, {"breakable":True}, True)

class Unbrekable(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("unbrekable", position, UNBREKABLE, {"breakable":False}, True)

class Bench(Block):
    def __init__(self, position: Vec3 | Sequence[float | int]):
        super().__init__("bench", position, BENCH, {"breakable":True}, True, "bench")