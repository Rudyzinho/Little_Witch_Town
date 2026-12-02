"""Writes the pack files around the model (manifests, client entity, render
controller, behaviour entity, texts) and zips both packs into ceratops.mcaddon.

    python MinecraftAddons/ceratops/build_ceratops.py    # model, animations, textures
    python MinecraftAddons/ceratops/pack_addon.py         # everything else + the .mcaddon
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RP, BP = HERE / "ceratops_RP", HERE / "ceratops_BP"
ID = "lwt:ceratops"
RP_UUID, RP_MOD = "1652309f-df0e-4870-af5d-cb3fcb22de8f", "21e1f1b2-3340-4351-a444-33d6262952e8"
BP_UUID, BP_MOD = "b5799500-1d16-4604-a8c4-d76a8cc25eb6", "5ebc4f7e-04af-46ae-94d0-50647aa0d72b"
VERSION = [1, 0, 0]
ENGINE = [1, 20, 80]
VARIANTS = ("golden", "dusk")


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def manifest(name, desc, uuid, mod, kind, dep=None):
    out = {"format_version": 2,
           "header": {"name": name, "description": desc, "uuid": uuid, "version": VERSION, "min_engine_version": ENGINE},
           "modules": [{"type": kind, "uuid": mod, "version": VERSION}]}
    if dep:
        out["dependencies"] = [{"uuid": dep, "version": VERSION}]
    return out


def resource_pack():
    write(RP / "manifest.json", manifest("Ceratops RP", "A frilled riding dinosaur - resources", RP_UUID, RP_MOD, "resources", BP_UUID))
    anims = {k: f"animation.ceratops.{k}" for k in ("walk", "idle", "look_at_target", "roar")}
    write(RP / "entity" / "ceratops.entity.json", {
        "format_version": "1.10.0",
        "minecraft:client_entity": {"description": {
            "identifier": ID,
            # the frill and the saddle blanket are alpha-cut plates: they need an alpha-tested material
            "materials": {"default": "entity_alphatest"},
            "textures": {v: f"textures/entity/ceratops/ceratops_{v}" for v in VARIANTS},
            "geometry": {"default": "geometry.ceratops"},
            "animations": anims,
            "scripts": {"animate": [
                "idle",
                {"walk": "math.clamp(q.modified_move_speed * 4.0, 0.0, 1.0)"},
                {"look_at_target": "!q.has_rider"},
            ]},
            "render_controllers": ["controller.render.ceratops"],
            "spawn_egg": {"base_color": "#e2ac48", "overlay_color": "#5c3e30"},
            "enable_attachables": False,
        }},
    })
    write(RP / "render_controllers" / "ceratops.render_controllers.json", {
        "format_version": "1.10.0",
        "render_controllers": {"controller.render.ceratops": {
            "arrays": {"textures": {"Array.skins": [f"Texture.{v}" for v in VARIANTS]}},
            "geometry": "Geometry.default",
            "materials": [{"*": "Material.default"}],
            "textures": ["Array.skins[q.variant]"],
        }},
    })
    lang = {
        "en_US": (f"entity.{ID}.name=Ceratops", f"item.spawn_egg.entity.{ID}.name=Spawn Ceratops", "action.interact.ride.ceratops=Ride"),
        "pt_BR": (f"entity.{ID}.name=Ceratops", f"item.spawn_egg.entity.{ID}.name=Gerar Ceratops", "action.interact.ride.ceratops=Montar"),
    }
    for code, lines in lang.items():
        write(RP / "texts" / f"{code}.lang", "\n".join(lines) + "\n")
    write(RP / "texts" / "languages.json", list(lang))


def behavior_pack():
    write(BP / "manifest.json", manifest("Ceratops BP", "A frilled riding dinosaur - behaviour", BP_UUID, BP_MOD, "data", RP_UUID))
    write(BP / "entities" / "ceratops.json", {
        "format_version": "1.20.80",
        "minecraft:entity": {
            "description": {"identifier": ID, "is_spawnable": True, "is_summonable": True, "is_experimental": False},
            "component_groups": {
                "lwt:golden": {"minecraft:variant": {"value": 0}},
                "lwt:dusk": {"minecraft:variant": {"value": 1}},
            },
            "components": {
                "minecraft:type_family": {"family": ["ceratops", "dinosaur", "mob"]},
                "minecraft:collision_box": {"width": 1.5, "height": 1.6},
                "minecraft:health": {"value": 40, "max": 40},
                "minecraft:movement": {"value": 0.24},
                "minecraft:navigation.walk": {"avoid_water": True, "avoid_damage_blocks": True},
                "minecraft:movement.basic": {},
                "minecraft:jump.static": {},
                "minecraft:can_climb": {},
                "minecraft:physics": {},
                "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
                "minecraft:nameable": {},
                "minecraft:leashable": {"soft_distance": 4.0, "hard_distance": 6.0, "max_distance": 10.0},
                "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
                "minecraft:healable": {"items": [{"item": "wheat", "heal_amount": 4}, {"item": "melon_slice", "heal_amount": 2}]},
                # the saddle is part of the model: anyone can climb on and steer
                "minecraft:rideable": {
                    "seat_count": 1, "family_types": ["player"], "interact_text": "action.interact.ride.ceratops",
                    "crouching_skip_interact": True, "pull_in_entities": False,
                    "seats": {"position": [0.0, 1.2, 0.05]},
                },
                "minecraft:input_ground_controlled": {},
                "minecraft:behavior.float": {"priority": 0},
                "minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.3},
                "minecraft:behavior.tempt": {"priority": 3, "speed_multiplier": 1.1, "items": ["wheat", "melon_slice"]},
                "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8},
                "minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 6.0, "probability": 0.02},
                "minecraft:behavior.random_look_around": {"priority": 8},
            },
            "events": {
                "minecraft:entity_spawned": {"randomize": [
                    {"weight": 80, "add": {"component_groups": ["lwt:golden"]}},
                    {"weight": 20, "add": {"component_groups": ["lwt:dusk"]}},
                ]},
            },
        },
    })


def package():
    out = HERE / "ceratops.mcaddon"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root in (RP, BP):
            for f in sorted(root.rglob("*")):
                if f.is_file():
                    z.write(f, f"{root.name}/{f.relative_to(root).as_posix()}")
    print("wrote", out.relative_to(HERE.parents[1]), f"({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    resource_pack()
    behavior_pack()
    package()
