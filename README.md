# Blossom Lamp

A 3D-printable lamp in the shape of OpenAI’s Blossom. Six curved LED strips light a translucent face, with seven openings all the way through. Choose a **desk stand** or a **wall mount** with hidden screw pockets. Both versions use the same reflector, diffuser and 78-pixel WLED layout.

[**Interactive manual**](https://pedrolacerda.github.io/blossom-lamp/Manual.html) · [Petal color preview](#petal-color-preview) · [WLED presets](#import-the-wled-presets) · [Printable manual](Manual.pdf) · [A1 print overview](Start_here.pdf) · [Filament buying guide](Filaments.pdf) · [License](LICENSE)

| Desk lamp | Wall lamp |
| :--- | :--- |
| [![Simulated six-color desk lamp with light reflecting off the tabletop](guide/colors/desk.webp)](Desk/README.md) | [![Simulated six-color lamp on a plaster wall, cable at the bottom](guide/colors/wall.webp)](Wall/README.md) |
| [Desk build](Desk/README.md) · [Warm white render](Desk/Desk_build/lamp.png) | [Wall build](Wall/README.md) · [Warm white render](Wall/Wall_build/lamp.png) |
| 210 mm tall on a 112 × 74 mm base | 204 × 204 × 34.6 mm, screws 140 mm apart |
| **4 plates** · 8 h 20 min · 335 g PLA | **3 plates** · 9 h 12 min · 364 g PLA |
| [Fit tests](Desk/Desk_fit_tests_A1.3mf) · [Full A1 project](Desk/Blossom_desk_A1.3mf) | [Fit tests](Wall/Fit_tests_A1.3mf) · [Full A1 project](Wall/Blossom_wall_A1.3mf) |
| [Print guide](Desk/A1_print_guide.pdf) · [Assembly](Desk/Desk_build/Build_guide.pdf) · [LED maps](Desk/Desk_build/Bench_maps_A4.pdf) | [Print guide](Wall/A1_print_guide.pdf) · [Assembly](Wall/Wall_build/Build_guide.pdf) · [LED maps](Wall/Wall_build/Bench_maps_A4.pdf) |

Both images simulate **Six petals**, preset 10 in [presets.json](presets.json), in a dim room. **Both designs are digital prototypes.** Fit, light output, stability, wall loading, adhesive retention and operating temperature still need physical testing. All 13 plates, including the sample sets, were sliced in Bambu Studio 2.9.2.65. Print estimates exclude fit tests and manual spool changes.

## Petal color preview

[**Try your own colors in the interactive preview**](https://pedrolacerda.github.io/blossom-lamp/Manual.html#petals). Tap a number, choose a color and scroll to **Through the diffuser**. Switch between Desk and Wall, compare Dim and Bright room lighting, or isolate the selected petal. The viewing options leave your WLED download unchanged.

Each view below lights just **one 13-LED strip**. Face the lamp with the cable down. P1 starts at the lower right and the numbers run counterclockwise. The hex codes are the values to enter in WLED.

| P1 · Orange · `#FF7733` | P2 · Pink · `#FF548C` | P3 · Cyan · `#00CCEE` |
| :---: | :---: | :---: |
| ![Orange lower-right petal glowing alone](guide/colors/petal-1.webp) | ![Pink right petal glowing alone](guide/colors/petal-2.webp) | ![Cyan upper-right petal glowing alone](guide/colors/petal-3.webp) |
| Lower right · LEDs 0–12 | Right · LEDs 13–25 | Upper right · LEDs 26–38 |
| **P4 · Violet · `#9875FF`** | **P5 · Blue · `#558CFF`** | **P6 · Mint · `#10DD96`** |
| ![Violet upper-left petal glowing alone](guide/colors/petal-4.webp) | ![Blue left petal glowing alone](guide/colors/petal-5.webp) | ![Mint lower-left petal glowing alone](guide/colors/petal-6.webp) |
| Upper left · LEDs 39–51 | Left · LEDs 52–64 | Lower left · LEDs 65–77 |

**What to expect from a print.** The LEDs shine sideways into a white reflector under a shared 1.2 mm milky PLA face. Light can spread a short way into the next strip at a junction. With all six on, look for a pale blend where cyan meets pink and a warmer patch where orange meets mint. The colors should stand out more in a dim room. Bright room light, filament tint, wall color and LED variation can all change what you see.

**Compare with your lamp.** [Import the library](#import-the-wled-presets), recall **Six petals** and leave master brightness at **20/255** with the **850 mA** limit enabled. To match the P3 picture, turn off the other five rows in Segments. The P3 shortcut alone selects a petal for editing. Recall Six petals to restore the original colors. If an entire different strip lights, check the [wiring map](https://pedrolacerda.github.io/blossom-lamp/Manual.html#rails).

These are [simulations from the printable geometry](tools/optics/README.md). The model estimates light spread and relative color. Actual brightness and color accuracy need measurements on a printed lamp.

## Build, wire and control the lamp

Open the [interactive manual](https://pedrolacerda.github.io/blossom-lamp/Manual.html) online or extract the project and open [Manual.html](Manual.html) offline. Keep the `guide` folder alongside it. Use the [illustrated PDF](Manual.pdf) at the bench.

- [Find a strip](https://pedrolacerda.github.io/blossom-lamp/Manual.html#rails) to see its rail, pixel range and connections.
- [Save a preset in WLED](https://pedrolacerda.github.io/blossom-lamp/Manual.html#presets) and try the [six lighting recipes](https://pedrolacerda.github.io/blossom-lamp/Manual.html#recipes) for OpenAI, Aurora, Relax, Rainbow, Sunset and Nightlight.
- [Plan individual petals](https://pedrolacerda.github.io/blossom-lamp/Manual.html#petals) by tapping a numbered strip to see its WLED segment, choose a color and toggle its power. Save the full design or just one petal.

The planner runs locally and never connects to the controller. You can follow the steps in WLED or copy a generated JSON command into a new preset. The commands assume the documented 78-LED layout and WLED 16.0.1. Back up presets first and keep the 850 mA limit enabled on each lamp.

| Manual pages | What to do |
| --- | --- |
| 2–4 | Identify the printed parts, choose compatible electronics and check the A1 samples. |
| 5–8 | Wire the fused 5 V supply, join Wi-Fi, set the WLED limiter and test two spare pixels. |
| 9–14 | Cut six 13-pixel strips, secure the cable, solder five jumpers and test with the face loose. |
| 15–16 | Bond the inserts and use the desk stand or mount the wall shell. |
| 17–19 | Save steady and animated presets, use a timer or supported button and back up WLED. |
| 20–22 | Diagnose faults, record the build and print the one-page bench checklist. |
| 23–25 | Configure the six lighting presets and control petals separately or in groups. |
| 26–27 | Import the complete preset library, try the petal shortcuts and restore a backup. |

The instructions assume an external controller with WLED preinstalled. The QuinLED Dig-Uno v4 example is board-specific. Verify your revision’s data pin, terminal labels and power ratings. Leave the lamp disconnected until the 850 mA limiter is saved. Use the separate actual-size wiring maps and drilling templates for measurements.

## Import the WLED presets

[**Download presets.json**](https://pedrolacerda.github.io/blossom-lamp/presets.json) · [Illustrated instructions](https://pedrolacerda.github.io/blossom-lamp/Manual.html#import) · [Petal shortcuts](https://pedrolacerda.github.io/blossom-lamp/Manual.html#shortcuts)

**Restore replaces every preset and playlist on that controller.** Back up first. To add just one look to your existing library, use the [individual commands](https://pedrolacerda.github.io/blossom-lamp/Manual.html#recipes) instead.

1. Save [`presets.json`](presets.json) from the root of the project. If your browser displays the JSON, use **Save as** or the download button on page 26 of the interactive manual. For your own colors, use **Download with my colors** in the [petal planner](https://pedrolacerda.github.io/blossom-lamp/Manual.html#petals). This exports the same library with your color and power choices in preset 10.
2. Open one lamp's WLED web interface on the same Wi-Fi. This file targets WLED 16.0.1 and the documented single 78-LED output. Check the **850 mA** limit and turn Sync off. The file leaves networking, wiring settings and current limits unchanged.
3. Open **Config → Security & Updates → Backup & Restore**. Choose **Backup presets**. Keep the downloaded backup under a dated name for that lamp. Review the preset IDs used at boot, by buttons and by timers. They will refer to the new library.
4. Under **Restore presets**, choose the new `presets.json` and press **Upload**. Leave **Restore configuration** alone. Cancel if WLED reports invalid JSON. Wait for **File Uploaded!**, reload the main page and open **Presets**. Try **Nightlight**, then **Six petals**. Repeat separately for the other lamp.
5. To undo the import, use **Restore presets** again with that lamp's saved backup. Reload and restore any trigger assignments you changed.

| Preset IDs | Names in WLED | Use |
| --- | --- | --- |
| 1, 2 | Warm desk, Outward | The original steady amber and outward wipe examples |
| 3–8 | OpenAI, Aurora, Relax, Rainbow, Sunset, Nightlight | Six whole-lamp scenes in that order |
| 10 | Six petals | Load six named 13-LED segments with individual colors |
| 11–16 | Edit petal 1 through Edit petal 6 | Quick load **P1–P6** selects one petal without changing any colors |
| 17 | Edit all petals | `P*` selects all six for the next edit |
| 21–26 | Toggle petal 1 through Toggle petal 6 | Switch one petal off or on while master Power is on |

**Load Six petals once before using petal controls.** Confirm six rows in Segments. Tap **P3**, choose **Effects → Solid** and change the first color slot. Only the upper-right petal should change. Use its row slider to dim it or **Toggle petal 3** to switch it off and on. Choose **P4** to keep editing. Reloading Six petals resets your edits.

Save your design to a free ID with **Use current state**, **Include brightness** and **Save segment bounds** on, and **Checked segments only** and **Apply at boot** off. After any whole-lamp scene, recall this design or **Six petals** before using shortcuts. With just one segment, petal 1 can affect the entire lamp and petals 2–6 are unavailable.

## Filaments to buy

One 1 kg spool of each 1.75 mm PLA below covers both lamps and both fit-test sets. If you have partial spools, use the rounded estimates below and leave extra for priming and retries. The [shopping list](Filaments.pdf) breaks down usage by lamp and plate.

| Plate and part | Bambu Lab example | Both lamps with tests |
| --- | --- | --- |
| 1 shell and 4 desk stand | [PLA Basic](https://store.bambulab.com/products/pla-basic) Black (10101) | 497 g |
| 2 reflector | [PLA Matte](https://store.bambulab.com/products/pla-matte) Ivory White (11100) | 139 g |
| 3 diffuser | PLA Basic Jade White (10100) | 90 g |

The estimates use the saved 3MF presets. For these examples, change filament 2 to **Bambu PLA Matte** and filament 3 to **Bambu PLA Basic** in both the fit-test and full projects, then reslice. For a matte shell and stand, try PLA Matte Charcoal (11101) with the Matte preset.

**Test the 1.2 mm diffuser sample over your LEDs first.** Jade White may give a soft glow. If it looks dim, try milky translucent PLA with its matching preset. Clear PLA can show individual LEDs. These filament choices have yet to be tested physically.

## Print on a Bambu Lab A1

1. **Download the kit.** Extract the full ZIP or clone the Git bundle. Open the matching fit-test 3MF as a project in Bambu Studio. A 204 mm shell needs a full-size A1. Keep the supplied orientation and 100% scale so the LEDs and inserts fit.
2. **Check the setup.** The projects use a 0.4 mm nozzle, textured PEI plate, 0.20 mm layers and 20% gyroid infill. Confirm the actual filament presets. Slice and inspect each plate before printing. There is one material per plate, so an AMS is optional.
3. **Try the samples.** Check the three nested sections and the diffuser with a light behind it. For the wall version, also test the cable route and both screw heads. Inspect the 9.6 mm bridge above the screw pocket. Keep support material out of the pocket.
4. **Print the lamp.** Use black PLA for the shell and desk stand, opaque white for the reflector and milky translucent white for the diffuser. The diffuser prints face down. Turn it over before assembly.

For the wall mount, print the [A4](Wall/Wall_build/Drilling_template_A4.pdf) or [US Letter](Wall/Wall_build/Drilling_template_Letter.pdf) template at actual size. Check the 50 mm bar and 140 mm spacing before drilling. Use anchors suited to your wall and test the fit low on the wall first.

## Light and power

Each lamp uses six runs of 13 individually addressable 5 V WS2812B LEDs. Choose bare 10 mm tape at 60 LEDs per metre. You need 1.30 m plus spare material. Follow the build guide for your version, especially the different cable paths.

Use an external certified 5 V, 3 A supply, a suitable WLED controller and a 2 A inline fuse. Set WLED’s current limit to **850 mA** before connecting the LEDs. Keep mains power outside the housing. Disconnect power before wiring and monitor heat during the first extended test.

## Edit or verify the design

| Version | Editable CAD | Print meshes | Source | Slicing results |
| --- | --- | --- | --- | --- |
| Desk | [STEP](Desk/Desk_build/CAD/Blossom.step) | [STLs](Desk/Desk_build/STL/) | [CadQuery](Desk/Desk_build/Source/) | [Report](Desk/Print_checks.json) |
| Wall | [STEP](Wall/Wall_build/CAD/Blossom_wall.step) | [STLs](Wall/Wall_build/STL/) | [CadQuery](Wall/Wall_build/Source/) | [Report](Wall/Print_checks.json) |

Run `python3 tools/verify.py` from the repository root to check the saved print projects, their SHA-256 hashes, the WLED library and local documentation links. This check uses only the Python standard library.

To regenerate the stock `presets.json` from the manual's recipes and LED map, open `Manual.html`, choose **Individual petal controls → Reset all six → Download with my colors** and replace the root file with the download. Keep the compact JSON formatting and the initial empty ID 0 for WLED's file reader.

For geometry checks, use Python 3.12 in a virtual environment. The two generators use the same dependencies.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r Desk/Desk_build/Source/requirements.txt
python Desk/Desk_build/Source/check.py
python Wall/Wall_build/Source/check.py
```

Run the corresponding `Source/model.py` to rebuild a version’s STEP and STL files. This overwrites its exports. If you change the design, update the Bambu Studio projects, reslice and check the guides and drilling templates against the new geometry.

## Credit and license

Inspired by [Martin Woodward’s Octolamp](https://github.com/martinwoodward/octolamp). The geometry was built independently in CadQuery. Printability checks used [Bambu Studio AI](https://github.com/heyixuan2/bambu-studio-ai) and [Bambu Studio](https://github.com/bambulab/BambuStudio).

The original code, lamp designs and documentation in this repository are released under the [MIT License](LICENSE). OpenAI owns the Blossom mark. The license grants no rights to that mark or to third-party materials. OpenAI’s [brand guidelines](https://openai.com/brand/) restrict use of the logo on tangible merchandise. See [third-party notices](NOTICES.md). This independent project has no affiliation with or endorsement from OpenAI.
