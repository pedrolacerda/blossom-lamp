# Blossom desk lamp for the Bambu Lab A1

**[Assembly and operating manual](../Manual.pdf)** · [Interactive LED map](../Manual.html#rails) · [WLED controls](../Manual.html#operate)

Read pages 5–14 before wiring. Try two spare pixels first and check the 850 mA limiter. Follow the desk cable route on page 10 and seat the stand on page 15. Print page 22 as a bench checklist. Open the HTML links from the extracted project in a browser.

[Print guide](A1_print_guide.pdf) · [Filament guide](../Filaments.pdf) · [Parts preview](Parts_preview.png) · [Assembled lamp](Desk_build/lamp.png)

The lamp stands 210 mm high on its 112 × 74 mm foot. The light assembly measures 204 × 204 × 27.2 mm. Use the stand and rear cable entry supplied with this desk version.

1. Open [Desk_fit_tests_A1.3mf](Desk_fit_tests_A1.3mf) **as a project** in Bambu Studio. Confirm your A1, 0.4 mm nozzle, actual spools and textured PEI plate. Leave the scale at 100%. Check Preview for each plate before printing. If you use a single external spool, disable AMS in the print dialog.
2. Print the three matching samples. Seat the white tray on the black ledge and turn the diffuser over to fit its skirt against the rails. Check that they fit without force. Try a light behind the sample to evaluate the face material.
3. Open [Blossom_desk_A1.3mf](Blossom_desk_A1.3mf). Print one plate at a time. Use black for plates 1 and 4, opaque white for 2 and milky translucent white for 3. The diffuser prints face down and looks mirrored on the bed.
4. Read the [illustrated build guide](Desk_build/Build_guide.pdf) and [wiring maps](Desk_build/Bench_maps_A4.pdf) before installing the LEDs. Use the 5 V setup and 850 mA WLED limit in the guide. Let the retaining silicone cure flat. The taller stand lip goes behind the lamp. Keep the cable clear of the cradle and support the controller separately.

The estimates below use the saved presets. If you buy the [suggested spools](../Filaments.pdf), select **Bambu PLA Matte** for plate 2 (Ivory White) and **Bambu PLA Basic** for plate 3 (Jade White) in both projects. Reslice and check the diffuser sample over your LEDs before printing the full face.

| Plate | Filament | Samples | Lamp |
| --- | --- | --- | --- |
| 1 · Shell | Black PLA Basic | 24 min · 5.12 g | 3 h 29 min · 177.47 g |
| 2 · Reflector | Opaque white PLA Basic | 15 min · 1.84 g | 1 h 55 min · 67.36 g |
| 3 · Diffuser | Milky white PLA Translucent | 13 min · 1.24 g | 1 h 28 min · 43.42 g |
| 4 · Stand | Black PLA Basic | — | 1 h 28 min · 46.60 g |
| **Total** | | **52 min · 8.2 g** | **8 h 20 min · 334.85 g** |

These Bambu Studio 2.9.2.65 estimates include machine startup on every plate. Allow extra time and filament for spool swaps, priming and retries. Choose the preset that matches your actual filament. Electronics and adhesive are separate.

## Verification

The [Bambu Studio AI skill](https://github.com/heyixuan2/bambu-studio-ai/tree/0b83d12603068f0e95b23757d964b1b5ddbd9679) scored each of the seven desk meshes 10/10. All were watertight and required no mesh repair. The A1 projects use 0.20 mm layers, six solid top and bottom layers, 20% gyroid infill and four walls on black parts or three on the inserts. Keep supports off.

Both editable projects were reopened and sliced with Bambu Studio. All seven plates used one filament each and returned no plate warnings. Check the [slicing results](Print_checks.json), [CAD verification](Desk_build/Source/verification.txt) and [build notes](Desk_build/README.md). The lamp still needs physical tests for fit, stability, light output, heat and adhesive retention. No print has been started.

Inspired by [Martin Woodward’s Octolamp](https://github.com/martinwoodward/octolamp). OpenAI owns the Blossom mark. This is an independent prototype. Review the [brand guidelines](https://openai.com/brand/) for restrictions on physical merchandise.
