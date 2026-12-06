# potcam-mount

A 3D-printed clamp mount for the **Babysense MaxView PRO camera**: clamp it to the rim of a flower pot,
a shelf edge or a cot rail, aim it with two lockable joints and click the camera on. No tools needed
to attach or remove the camera.

![Assembly](docs/assembly.png)

| Side view | Camera plate | Arm |
|---|---|---|
| ![Side](docs/side.png) | ![Plate](docs/plate.png) | ![Arm](docs/arm_logo.png) |

## How it works

- **Clamp:** C-clamp for rims and edges **3–28 mm** thick. An M6 bolt with a printed knob pushes a
  printed pressure pad; ribs on the opposite jaw keep it from sliding.
- **Two lockable joints:** serrated faces with **24 teeth (15° steps)**, each locked by an M5 bolt and
  a printed knob. Both axes are parallel. Joint 1 leans the arm over the pot, joint 2 levels the plate
  again. The camera's own motor does the pan and tilt for the fine aim.
- **Camera click-on, no thread:** the camera has a **keyhole slot in its base** (made for hanging it on a
  wall screw). The plate carries a printed mushroom pin that fits this keyhole. Set the camera down,
  slide it 6.7 mm forward, and a spring tongue in the plate snaps a nub into the keyhole entry. That
  locks it. To remove it, push the camera back firmly (60° release ramp) and lift it off.
- **Rim on the plate:** a 3.5 mm rim holds the front ±85° of the base. The back stays open for the
  **USB-C plug and the pairing button**.
- acta.lab logo engraved on the arm.

## Camera data

All camera geometry comes from the vendor's 3D model, measured with `tools/` (details: [ref/camera.md](ref/camera.md)):
round base Ø 80.4 mm, rubber feet r 25.4–31.1 mm, keyhole entry Ø 7.7 mm → slot 4.25 mm × 8.8 mm,
lip 2.06 mm, USB-C 8–12 mm above the base on the back.

## Parts (`out/`, already in print orientation)

| File | Qty | Size | Notes |
|---|---|---|---|
| `clamp.stl` | 1 | 67 × 50 × 22 mm | C-clamp + joint 1 base, M5 nut trap, M6 nut slot |
| `arm.stl` | 1 | 106 × 26 × 7 mm | 80 mm between joints, logo face on the bed |
| `stem.stl` | 1 | 33 × 26 × 19 mm | joint 2 base + flange under the plate |
| `plate.stl` | 1 | Ø 84 × 9.9 mm | rim, keyhole pin, spring detent, 3 countersunk M3 holes |
| `knob_m5.stl` | 2 | Ø 28 mm | joint knobs (press an M5 bolt head in) |
| `knob_m6.stl` | 1 | Ø 32 mm | clamp knob (press the M6 bolt head in) |
| `pad.stl` | 1 | Ø 18 mm | pressure pad, screw onto the M6 tip |
| `potcam_mount.step` / `.FCStd` | – | – | for editing |

## Bill of materials

| Qty | Part |
|---|---|
| 2 | M5 × 25 hex bolt + M5 nut (joints) |
| 1 | M6 × 50 hex bolt + M6 nut (clamp) |
| 3 | M3 × 10 countersunk screw (plate → stem, cut their own thread in the 2.5 mm pilot) |

## Printing

PLA, 0.2 mm layers, 3–4 walls, 30 % infill, **no supports**. The tongue in the plate is the spring:
print the plate with at least 3 walls and no ironing on top. If the detent is too stiff or too loose,
change `NUB_ENGAGE` (default 2.0 mm) or `TONGUE_T` (2.2 mm) in `mount.py`.

## Assembly

1. Press the M5 nuts into the clamp tower and the stem, the M6 nut into the slot in the outer jaw.
2. Press the bolt heads into the knobs (hot bolt or a drop of glue).
3. Clamp → arm (joint 1) and arm → stem (joint 2) with the M5 knobs.
4. Screw the plate onto the stem flange with 3 × M3 countersunk screws.
5. Screw the M6 knob through the outer jaw and twist the pad onto its tip.
6. Camera: set it down with the keyhole over the pin, the USB side towards the open side of the rim,
   slide it towards the rim until it clicks.

## Verified in code

`check.py` (run with FreeCAD) checks:

- every part is a valid solid
- the camera body does not touch the plate rim, neither when locked nor while sliding on
- 21 joint poses (J1 −60…+30°, J2 ±30° around level): no collisions between clamp, arm, stem, plate
  and camera
- keyhole fit: shank 3.8 in the 4.25 slot, head 7.2 through the 7.7 entry, 0.25 mm lip play, head top
  4.6 mm into a 5.15 mm cavity
- detent: 2 mm engagement, tongue strain 0.73 % (PLA limit ~2 %), ~4 N spring force

Not verified yet: the real print. The keyhole numbers come from the vendor model, not from a caliper.

```bash
cd potcam-mount
PCM_MODE=all freecad.cmd run.py      # check + build, ~13 min (joint sweep)
PCM_MODE=build freecad.cmd run.py    # build only
```

## Parameters

Top of [`mount.py`](mount.py): `GAP` (clamp opening), `ARM_L` (80 mm), `N_TEETH`, `RIM_H`, `RIM_ARC`,
`PIN_SHANK`/`PIN_HEAD`/`PIN_CLEAR`, `NUB_ENGAGE`, `TONGUE_*`, `LOGO_ENGRAVE`.

## Related

- [slate-case](https://github.com/TheCabbageBaggage/slate-case) – wall case for the SLATE e-paper panel,
  same design approach.

## Sources

- Camera: Babysense MaxView PRO (model MVPRO-2CAM EU, e.g. [Amazon B0FLJW6CTT](https://www.amazon.de/dp/B0FLJW6CTT),
  [add-on camera](https://babysense.de/en/products/add-on-camera-for-video-baby-monitor-maxview)). Dimensions
  measured from the 3D model on the manufacturer's product page. The model itself is not redistributed here.
- This project is not affiliated with Babysense.

## License

**[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)**, see [LICENSE](LICENSE):
free to use, print, modify and share for non-commercial purposes. Remixes must credit
*potcam-mount by Linus Kohl*, link to `https://github.com/TheCabbageBaggage/potcam-mount` and use the
same licence. No selling of files, prints or kits without written permission.

The **acta.lab name and logo** (`assets/` and the engraving on the arm) are trademarks of acta.lab and are
not licensed for reuse. Remixes must not carry them: set `LOGO_ENGRAVE = False` and rebuild.
