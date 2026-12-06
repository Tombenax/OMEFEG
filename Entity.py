from BlenderModel import attach_blender_model
from Vec3 import Vec3
from importlib import import_module
import inspect
from math import radians
from Render import load_obj


class Entity:
    def __init__(self, model: str, pos: Vec3, tex: int, script_name: str):
        self.model = model
        self.pos = pos

        self.script = import_module(
            f"Entities_behaviur_scripts.{script_name}"
        )

        if model.endswith(".omefeg"):
            attach_blender_model(
                GENERAL_USE_MODEL, self.model, self.model, pos, tex
            )

        else:
            v, i = load_obj(self.model)
            GENERAL_USE_MODEL.add_model(self.model, vertices=v, indices=i)
            GENERAL_USE_MODEL.add_instances([pos], [tex], self.model)

        self._model_index = (
            len(GENERAL_USE_MODEL.instanedmodels[self.model].instances) - 1
        )

        self.script.init(self)

        self._task = None
        self._wait_time = 0
        self._start_pos = None

        self.rotation = Vec3(0, 0, 0)

        self.dt = 0

        ENTITIES.append(self) #ENTITIES in builtins

    def update(self, dt, player, world):
        self.dt = dt

        if self._task is None:
            result = self.script.update(self, player, world)

            if inspect.isgenerator(result):
                self._task = result
            else:
                return

        self._wait_time -= dt

        if self._wait_time > 0:
            return

        try:
            self._wait_time = next(self._task)
        except StopIteration:
            self._task = None

    def wait(self, seconds):
        yield seconds

    def set_pos(self, pos: Vec3):
        GENERAL_USE_MODEL.set_instance_position(
            self.model, self._model_index, pos
        )
        self.pos = pos

    def move(self, move: Vec3):
        GENERAL_USE_MODEL.move_instance(
            self.model, self._model_index, move
        )
        self.pos += move

    def move_in_time(self, move: Vec3, time: float):
        start_pos = self.pos.copy()
        elapsed = 0

        while elapsed < time:
            elapsed += self.dt

            progress = min(elapsed / time, 1.0)

            target_pos = start_pos + move * progress

            self.set_pos(target_pos)

            yield 0

    def play_animation(self, animation_name, loop=True):
        if getattr(GENERAL_USE_MODEL, "supports_instance_animations", False):
            GENERAL_USE_MODEL.play_animation(
                self.model, animation_name, self._model_index, loop
            )
        else:
            GENERAL_USE_MODEL.play_animation(
                self.model, animation_name, loop
            )

    def stop_animation(self, reset=False):
        if getattr(GENERAL_USE_MODEL, "supports_instance_animations", False):
            GENERAL_USE_MODEL.stop_animation(
                self.model, animation_name, self._model_index, reset
            )
        else:
            GENERAL_USE_MODEL.stop_animation(self.model, reset)

    def set_rotation(self, pitch, yaw, roll):
        self.rotation.x = pitch
        self.rotation.y = yaw
        self.rotation.z = roll

        GENERAL_USE_MODEL.set_instance_rotation(self.model, self._model_index, self.rotation)