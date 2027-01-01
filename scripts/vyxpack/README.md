# Vyx-Craft textures

Builds two sets of resource packs that cover every block and item of the game and of all our mods, with normal and material maps (LabPBR 1.3):

| packs | drawing | result |
|---|---|---|
| `Vyx-Craft-Textures-16x-*.zip` | the original 16 x 16 grid | 64 x 64 per block face |
| `Vyx-Craft-Textures-32x-*.zip` | redrawn on a 32 x 32 grid | 64 x 64 per block face |

Each set has one pack per family: Terrain, Building-Blocks, Plants, Machines, Items, Chests-Armor-Models. No texture is in two of them, so they
can be switched on and off one by one, and the two grids can be mixed.

They replace Pixlli. Nothing in them comes from Pixlli's files: every texture is made from the original of the game or the mod.

## Steps

    alias vp='OPENBLAS_NUM_THREADS=1 uv run -q --with pillow --with numpy --with scipy python -W ignore -m'
    vp scripts.vyxpack.plan                                    # reads the mods (again after every mod update)
    vp scripts.vyxpack.stitch                                  # does everything fit on the game's texture sheet?
    vp scripts.vyxpack.families.machines_faces                 # where the faces lie on machine sheets (after plan)
    vp scripts.vyxpack.families.plants_boxes                   # which plants lie on model boxes (after plan)
    vp scripts.vyxpack.families.items_layers                   # outlines of items made of several layers (after plan)
    vp scripts.vyxpack.foliage                                 # 3D leaves, into static/
    vp scripts.vyxpack.sheet out.png --pixlli stone '^create:block/' --n 20     # look at results
    vp scripts.vyxpack.build draw --grid 32 --family terrain   # one family, all mods (--match REGEX for a part)
    vp scripts.vyxpack.build pack --grid 32 --out dist         # one pack per family

## The style

1. Every square of the drawing is a flat tile. Squares of one tone are one plate. A lighter plate lies higher.
2. Between two plates is one wall, one texel wide, that falls ONE way: bright on the side to the light, dark on the other.
   Never a groove on both sides of a border, never a blur across one.
3. Things are built of pieces: bricks stand out of their joints, planks are boards with a seam, a frame lies on its panel,
   a bolt sits on the plate, a screen lies in its housing. A piece is ONE plate with a clear edge, not a hill of noise.
4. Quiet grain fits the material: wood runs with the board, metal is smooth with few marks, stone is fine pits, cloth is woven.
   The grain must not hide the drawing.
5. The color and the drawing of the original stay recognizable, with all their detail. Tinted textures (grass, leaves, water)
   keep their gray values. Textures that lie side by side (connected textures, top and bottom of a door) must still match.
6. Edges are sharp and straight. No ragged or nibbled lines, no rounded corners on bricks and panels.
7. On the 32 grid nothing may look like the old 16 grid blown up: seams are one square wide, stairs have half the step,
   large even patches carry finer plates. It is a finer drawing of the same thing, not noise on top.
8. Material map: metal only where it is metal (230 iron, 231 gold, 234 copper and brass, 255 other colored metals), polished things
   smoother than raw ones, light (alpha channel) only for what really glows: lamps, lava, screens, fire, glowing crystals.

## Code

- `core.py` renders one frame from a drawing and a `Look` (materials, height offsets, glow, ...). Shared.
- `draw32.py` redraws a face for the 32 grid: `seams` for built things (`Look.square`), `grid32.sources` for natural shapes. Shared.
- `family.py` has `Tex`, `default_look` (a first guess of materials from the old rules) and `render_all`. Shared.
- `families/<name>.py` has `render(t) -> (color, normal, material)` and holds everything special to its textures:
  - `terrain` stone, soil, sand, ores, crystals, ice and snow in the ground
  - `built` bricks, planks, logs, metal blocks, glass, cloth, decorative blocks
  - `plants` leaves, flowers, crops, mushrooms, coral, fluids, fire
  - `machines` faces of machines and furniture, and model sheets that hold several faces
  - `items` everything you hold (16 x 16 items use the approved style of `scripts/pixlli/pixlli_items.py`)
  - `models` what the game draws by code: chests, beds, signs, pots, worn armor, machine models
- `static/` files that are copied as they are, such as block models.
- `build.py` draws and packs. `deepen` stretches the height maps of everything placed in the world for the 3D effect (POM). Each pack
  also holds `assets/minecraft/optifine/texture.properties`; without it shaders do not know the maps are LabPBR and ignore glow,
  occlusion, skin light and wetness.
- Torch light in Eclipse ignores the normal map. Indoors only the occlusion map (`contact` in `core.py`) and the height show relief,
  and only with `MATERIAL_AO=true` in `shaderpacks/Eclipse-Shader-Unstable.zip.txt`. `sheet.py --torch` shows that look.

All textures together must stay below 268 megapixels (16384 x 16384), or the game cannot load them. `plan` and `pack` print the sum.
