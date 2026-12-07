# potcam-mount

A **fully 3D-printed** clamp mount for the **Babysense MaxView PRO camera**: clamp it to the rim of a
flower pot, a shelf edge or a cot rail, aim it with two lockable joints and click the camera on.
**No purchased parts**: no screws, nuts or inserts. Everything prints in PLA without supports.

![Assembly](docs/assembly.png)

| Side view | Logo side | Camera plate | Clamp + joint |
|---|---|---|---|
| ![Side](docs/side.png) | ![Logo side](docs/logo-side.png) | ![Plate](docs/plate.png) | ![Clamp](docs/clamp.png) |

## How it works

- **Clamp:** C-clamp for rims and edges **3–28 mm** thick. A printed **M16 thumb screw** runs in a
  thread printed into the outer jaw and pushes a swivel pad that snaps onto its tip. Ribs on the
  opposite jaw keep it from sliding.
- **Two lockable joints:** serrated faces with **24 teeth (15° steps)**. Each is locked by a printed
  **M12 thumb bolt** that passes through the arm and threads directly into the clamp or stem half. There is
  no nut. Both axes are parallel: joint 1 leans the arm over the pot, joint 2 levels the plate again. The
  camera's own motor does the pan and tilt for the fine aim.
- **Plate on a dovetail:** the camera plate slides onto a dovetail on the stem and is secured with a
  printed lock pin. The pin head sits flush in a counterbore under the camera.
- **Camera click-on, no thread:** the camera has a **keyhole slot in its base** (made for a wall screw).
  A printed mushroom pin on the plate fits it. Set the camera down, slide it 6.7 mm forward, and a
  spring tongue in the plate snaps a nub into the keyhole entry. To remove it, push the camera back firmly
  (60° release ramp) and lift it off.
- **Rim:** 3.5 mm high, holds the front ±85° of the base. The back stays open for the **USB-C plug and
  the pairing button**.
- acta.lab logo engraved on the arm.

## Designed for printing

| Rule | How |
|---|---|
| no supports | every part has one flat face on the bed; all overhangs ≤ 45° |
| printable threads | custom profile with **45° flanks** (90° included instead of ISO 60°), coarse pitch 2.5 mm, 0.4 mm play, chamfered lead-ins; joint threads and bolts print vertically |
| horizontal holes | teardrop roofs (clamp thread, lock-pin hole) |
| short bridges only | max 13.5 mm (dovetail groove), all others < 10 mm |
| strong where loaded | lock pin prints lying on a flat (layers along the pin); joint teeth print facing up |
| no bed-side detail | logo on the face that prints on top |

`check.py` verifies this per part in print orientation. Result for v2.0: no overhang above 45°,
largest bridge 13.5 mm. The only thing above 45° is the thread helix (50.5° locally, because of the lead).

## Parts (`out/`, already in print orientation)

| File | Qty | Size (mm) | Notes |
|---|---|---|---|
| `clamp.stl` | 1 | 74 × 53 × 24 | C-clamp, joint 1 teeth, M12 thread, M16 jaw thread |
| `arm.stl` | 1 | 112 × 32 × 9 | 80 mm between joints, teeth up, logo on top |
| `stem.stl` | 1 | 43 × 56 × 15 | joint 2 teeth + M12 thread, dovetail |
| `plate.stl` | 1 | Ø 84 × 12 | rim, keyhole pin, spring detent, dovetail groove |
| `joint_bolt.stl` | 2 | 34 × 18 × 27 | M12 × 2.5 thumb bolt, head down |
| `clamp_screw.stl` | 1 | Ø 32 × 52 | M16 × 2.5 thumb screw, head down |
| `pad.stl` | 1 | Ø 20 × 11 | swivel pad, grip face down |
| `lock_pin.stl` | 1 | 10 × 7.5 × 3.4 | lies on its flat |
| `potcam_mount.step` / `.FCStd` | – | – | assembly for editing |

Total ≈ 120 cm³ PLA.

## Printing

PLA, 0.2 mm layers, **4 walls**, 30 % infill (bolts and screw: 100 % or 6 walls), no supports.
Tune the fit in `mount.py` if needed:

| Too tight / too loose | Parameter (default) |
|---|---|
| threads | `THREAD_CLR` (0.4 mm diametral play) |
| dovetail | `DT_CLR` (0.25 mm) |
| camera detent | `NUB_ENGAGE` (2.0 mm), `TONGUE_T` (2.2 mm) |
| keyhole pin | `PIN_CLEAR` (0.25 mm) |

Print `joint_bolt.stl` first and screw it into the clamp. That tests your printer's thread tolerance
in about 30 minutes.

## Assembly

1. Screw the clamp screw into the outer jaw from outside and press the pad onto its tip. It slides in
   sideways and a small pinch holds it.
2. Clamp → arm: teeth into teeth, joint bolt through the arm into the clamp, hand-tight.
3. Arm → stem the same way.
4. Slide the plate onto the stem's dovetail (open end of the groove first) and push in the lock pin
   from above.
5. Camera: keyhole over the pin, USB side towards the open side of the rim, slide forward until it clicks.

## Verified in code

`check.py` (FreeCAD; `PCM_MODE=all freecad.cmd run.py`, ~15 min) checks:

- all 8 parts are valid single solids
- **assembly fit:** joint bolts in clamp/stem/arm, clamp screw in the jaw, lock pin, dovetail: no
  interference (the thread phase is found by rotating the bolt, as when screwing it in)
- camera body vs plate rim, locked and while sliding on: no contact
- **21 joint poses** (J1 −60…+30°, J2 ±30° around level), incl. bolts, screw and pin: no collisions
- printability per part (see above)
- keyhole: shank 3.8 in the 4.25 slot, head 7.2 through the 7.7 entry, 0.25 mm lip play
- detent: 2 mm engagement, tongue strain 0.73 % (PLA ~2 %)

Not verified: a real print. The keyhole numbers come from the vendor 3D model, not from a caliper.
Printed thread fit depends on the printer, so print the bolt test first.

## Camera data

Measured from the vendor's 3D model with `tools/` (details: [ref/camera.md](ref/camera.md)): round base
Ø 80.4 mm, rubber feet r 25.4–31.1 mm, keyhole entry Ø 7.7 mm → slot 4.25 mm, lip 2.06 mm, USB-C 8–12 mm
above the base on the back.

## Versions

| Tag | Notes |
|---|---|
| `v1.0` | M5/M6/M3 hardware, printed knobs |
| `v2.0` | **fully printed** (threads, pins, dovetail), print-optimised – current |

## Related

- [slate-case](https://github.com/TheCabbageBaggage/slate-case) – wall case for the SLATE e-paper panel,
  same design approach.

## Sources

- Camera: Babysense MaxView PRO (model MVPRO-2CAM EU, e.g. [Amazon B0FLJW6CTT](https://www.amazon.de/dp/B0FLJW6CTT),
  [add-on camera](https://babysense.de/en/products/add-on-camera-for-video-baby-monitor-maxview)). Dimensions
  measured from the 3D model on the manufacturer's product page. The model itself is not redistributed.
- This project is not affiliated with Babysense.

## License

**[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)**, see [LICENSE](LICENSE):
free to use, print, modify and share for non-commercial purposes. Remixes must credit
*potcam-mount by Linus Kohl*, link to `https://github.com/TheCabbageBaggage/potcam-mount` and use the
same licence. No selling of files, prints or kits without written permission.

The **acta.lab name and logo** (`assets/` and the engraving on the arm) are trademarks of acta.lab and are
not licensed for reuse. Remixes must not carry them: set `LOGO_ENGRAVE = False` and rebuild.
