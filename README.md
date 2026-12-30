# One-eye Knight

[한국어](README.ko.md)

![The assembled knight](docs/img/front.jpg)

*A computer picture made from the kit parts. Not a photo.*

A robot figure about 18 cm tall with one orange eye, a lance, a shield and wings. It comes on 14 plates like a model kit: print them in resin, cut out 241 parts and push them together.

> **v0.1. Nobody has printed this yet, including us.** The parts fit together in the computer. Print the small [fit test](files/fit_test.stl) before anything else, and tell us in the Issues which number fitted your printer.

![The 241 parts fly together](docs/img/reel.gif)

*The real kit parts, animated on a computer. The code underneath is for show. [Watch it with sound](docs/reel.mp4).*

## What is in here

| Folder | What |
|---|---|
| [`files/fit_test.stl`](files/fit_test.stl) | Print this first: five hole sizes and one ball joint |
| [`files/plates`](files/plates) | The whole kit on 14 plates, sorted by colour |
| [`files/parts`](files/parts) | The same 241 parts one by one, if you only need a few |
| [`docs`](docs/assembly.md) | [Assembly guide](docs/assembly.md) with numbered exploded views |
| [`design`](design) | The Python programs that draw the knight and cut it into parts |

## Numbers

| | |
|---|---|
| Height | about 18 cm to the top of the helmet |
| Parts | 241 |
| Plates | 14, up to about 128 × 78 mm: navy 5, white 4, dark grey 3, silver 1, orange 1 |
| Resin | about 245 ml for all plates, without supports |
| Gap between pin and hole | 0.05 mm |

![All plates](docs/img/plates.jpg)

## What has been checked

By computer, not by hand:

- Every part can be pushed into place without hitting a part that is already there: 0 of 241 blocked.
- All 256 print files are closed solids.
- How far the joints turn before something touches:

| Joint | Range |
|---|---|
| Neck | tilts 20° each way |
| Shoulder | swings 120° forward and back, lifts 35° sideways |
| Elbow | 95° |
| Hip | 30° forward and back, 20° out |
| Knee | 115° at the thigh plus 70° at the shin |
| Waist | tilts 5 to 10° |

What the computer does not know: how much your resin shrinks, how strong the pins are, whether the joints stay stiff after a month on the shelf.

## Printing

1. Print `fit_test.stl` and try the pins and the ball joint.
2. Slot number 3 fits? Print the plates. Another number? Change `PIN` in `design/engine.py` and build the kit again.
3. Follow the [assembly guide](docs/assembly.md).

Resin is needed: pins are down to 1 mm thick, which is too fine for most filament printers.

![Back](docs/img/back.jpg) ![Head and chest](docs/img/bust.jpg)

## Change it

Needs Blender 5 and Python with `numpy scipy manifold3d trimesh pillow`. Run inside `design`, in this order:

```
blender -b -P export.py     # draws the outside shape
python assemble.py          # adds pins, holes and joints, cuts it into parts
python check.py             # looks for blocked parts, measures the joints
python posing.py            # works out the standing pose
python runner.py            # lays the parts out on plates
blender -b -P kitshot.py -- hero explode runner    # pictures and exploded views
python pack2.py             # writes the files and the guide to design/out
```

Comments in the code are in Korean.

## Safety

- Liquid resin: gloves, fresh air, safety glasses. Do not touch uncured parts.
- Not a toy for small children: small parts and a pointed lance.

## Licence

By **adabana**. [CC BY-NC 4.0](LICENSE): print it, change it and share it, as long as you name adabana and link here. **Selling the files, prints or kits is not allowed.** Ask first if you want to do something commercial.
