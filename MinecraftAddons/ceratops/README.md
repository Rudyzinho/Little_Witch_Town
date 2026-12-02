# Ceratops — Bedrock add-on

A frilled, beaked riding dinosaur modelled from a reference sketch: golden hide with a pink belly and throat,
a scalloped frill, a leather hood with eye holes, a ring bridle with reins, and a leather saddle blanket.

- **Install:** open `ceratops.mcaddon` (or copy `ceratops_RP` / `ceratops_BP` into `resource_packs` / `behavior_packs`).
- **In game:** `/summon lwt:ceratops`, or the spawn egg. Interact to ride; it follows wheat / melon slices; heals with them.
- **Variants:** `golden` (80 %) and `dusk` (20 %), picked at spawn (`q.variant`).
- **Animations:** `walk` (driven by `q.modified_distance_moved`), `idle` (breathing, tail sway, jaw), `look_at_target`; `roar` and `stride` clips are included.
- **Material:** `entity_alphatest` — the frill and the saddle drape are alpha-cut plates.

## Rebuilding

```bash
pip install numpy pillow        # Node 18+ is also used by the visibility pass
python MinecraftAddons/ceratops/build_ceratops.py --check   # geometry checks
python MinecraftAddons/ceratops/build_ceratops.py           # model, animations, textures
python MinecraftAddons/ceratops/pack_addon.py               # manifests, entity files, .mcaddon
```

The builder uses the forge in `.claude/mcbemodelingmasterAI/tools`. Previews in `previews/` are drawn by that
repository's game-true renderer (no game, no Blockbench).

**Not yet checked in the game:** the rider seat height (`seats.position` in the BP entity, now `[0, 1.2, 0.05]`),
the look of the colours under in-game lighting, and the walk cycle speed.
