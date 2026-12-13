# Blossom wall lamp for Bambu Lab A1

**[Assembly and operating manual](../Manual.pdf)** · [Interactive LED map](../Manual.html#rails) · [WLED controls](../Manual.html#operate)

Read pages 5–14 before wiring. Try two spare pixels first and check the 850 mA limiter. Use the recessed wall cable tie on page 10 and follow pages 15–16 for closure and mounting. Print page 22 as a bench checklist. Open the HTML links from the extracted project in a browser.

[Start with the print guide](A1_print_guide.pdf) · [Filament guide](../Filaments.pdf) · [See the finished design](Wall_build/lamp.png) · [See parts on the bed](Parts_preview.png)

The assembled lamp measures 204 × 204 × 34.6 mm. This edition adds a stepped cable-tie recess so straight lines can span the pocket before the short oval holes start. The screw spacing, LED route and two optical inserts are unchanged. Use the shell and cord sample in this package together.

1. Open [Fit_tests_A1.3mf](Fit_tests_A1.3mf) **as a project** in Bambu Studio. Confirm the full-size A1, 0.4 mm nozzle, textured PEI plate and filament preset for the actual spool. Keep 100% scale and the saved orientation. Slice and inspect each plate locally. Only send a plate after checking the preview.
2. Start with black PLA on plate 1. The wide keyhole entry sits against the bed. Check the bridge for sagging and test both screws. Check that the cable fits and the tie lock sits inside its recess. Then fit the short white reflector and translucent lens from plates 2 and 3 into the black shell section. Check the lens over a light before committing to the full print.
3. Open [Blossom_wall_A1.3mf](Blossom_wall_A1.3mf) and repeat the three-plate sequence with the same settings. Print one plate at a time. Change the spool between plates if using an external spool and turn off AMS in the send dialog. The diffuser is face down and looks mirrored in the project.
4. Use the [assembly guide](Wall_build/Build_guide.pdf), [LED maps](Wall_build/Bench_maps_A4.pdf) and [A4](Wall_build/Drilling_template_A4.pdf) or [Letter](Wall_build/Drilling_template_Letter.pdf) template. Print the template at actual size and measure the 50 mm bar and 140 mm hole spacing. Read the [wiring and mounting notes](Wall_build/README.md) before powering or hanging the lamp.

The estimates below use the saved presets. If you buy the [suggested spools](../Filaments.pdf), select **Bambu PLA Matte** for plate 2 (Ivory White) and **Bambu PLA Basic** for plate 3 (Jade White) in both projects. Reslice and check the diffuser sample over your LEDs before printing the full face.

| Plate | Filament | Samples | Lamp |
| --- | --- | --- | --- |
| 1 | Bambu PLA Basic, black | 45 min · 14.34 g | 5 h 49 min · 253.14 g |
| 2 | Bambu PLA Basic, opaque white | 15 min · 1.84 g | 1 h 55 min · 67.36 g |
| 3 | Bambu PLA Translucent, milky white | 13 min · 1.24 g | 1 h 28 min · 43.42 g |
| **Total** | | **1 h 13 min · 17.42 g** | **9 h 12 min · 363.92 g** |

Bambu Studio 2.9.2.65 estimates include machine startup for each plate. Allow extra time and material for manual swaps, priming and retries. Use a profile appropriate to your spool if substituting a different PLA. Electronics, screws, anchors and adhesive are separate.

## Verification

The [Bambu Studio AI skill](https://github.com/heyixuan2/bambu-studio-ai/tree/0b83d12603068f0e95b23757d964b1b5ddbd9679) checked all eight meshes for the A1. All were watertight and needed no repair. The full parts and three matching insert-fit sections scored 10/10. The revised cord sample scored 8.9/10 and passed the thickness check. The screw sample scored 8.5/10 because the 9.6 mm pocket bridge triggered the overhang check. Leave supports off here to avoid trapping material.

The projects keep the samples and final parts at the same 0.20 mm layer height, with six solid layers on each face and 20% gyroid infill. The black parts have four wall loops and the white parts have three. These settings keep bridge heights and fits consistent across the parts. Bambu Studio sliced all six plates with one material per plate and no plate warnings. See [print checks](Print_checks.json) and [CAD checks](Wall_build/Source/verification.txt). The projects are editable and contain no pre-sliced print jobs.

**Physical checks remain essential.** Test the mount low on a suitable wall, support the lead and controller separately and confirm that the lamp stays cool. Follow the 5 V setup and WLED current limit in the build guide. The prototype has not been physically printed, load tested or thermally tested.

Inspired by [Martin Woodward’s Octolamp](https://github.com/martinwoodward/octolamp). This is an independent project. OpenAI owns the Blossom mark. Review the [brand guidelines](https://openai.com/brand/) before making or distributing branded items.
