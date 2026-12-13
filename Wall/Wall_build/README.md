# Blossom wall lamp

**[Assembly and operating manual](../../Manual.pdf)** · [Interactive LED map](../../Manual.html#rails) · [WLED controls](../../Manual.html#operate)

Read pages 5–14 before wiring. Try two spare pixels first and check the 850 mA limiter. Use the recessed wall cable tie on page 10 and follow pages 15–16 for closure and mounting. Print page 22 as a bench checklist. Open the HTML links from the extracted project in a browser.

![CAD render of the wall-mounted lamp](lamp.png)

**Converting a desk lamp?** Print only [01_wall_shell.stl](STL/01_wall_shell.stl) and the small [screw](Fit_test/test_screw.stl) and [cord](Fit_test/test_cord.stl) samples. The reflector and diffuser are identical to the desk version. Disconnect power, release the inserts carefully and reroute the existing 5 V lead through the bottom opening. Check cable size and length first. The stand is omitted.

**New build?** Start with the [illustrated build guide](Build_guide.pdf). The three [STLs](STL/) are in print orientation. Print them separately at 100% in mm. The diffuser sits face down on the print bed and will look mirrored until turned over. The assembled wall lamp measures 204 × 204 × 34.6 mm.

## Wall installation

Use the [A4](Drilling_template_A4.pdf) or [US Letter](Drilling_template_Letter.pdf) template. Print at actual size with scaling off. Verify the 50 mm scale and the 140 mm distance between targets before marking the wall. The template shows the front view. Hold its text toward you. Keep the top arrow upright.

| Feature | Specification |
| --- | --- |
| Screw centers | Level, 140 mm apart. From the front, the left screw is 59 mm left of the lamp center and the right screw is 81 mm right. Both are about 44.5 mm above it. |
| Two pan-head screws | Measure the hardware. Shank Ø3.5–4.0 mm, head Ø7.4–8.0 mm, head height up to 3.2 mm. Use a flat bearing surface under the head. |
| Wall gap | Leave 3.4 mm from the finished wall to the underside of each head. Check with the screw sample. |
| Clearance | Leave at least 15 mm free above the lamp. Both heads enter the wide openings. Lower the shell 9–10 mm until seated. Lift it to remove. |
| Power lead | Centered at the bottom. Flexible low-voltage jacket up to Ø3.4 mm, tie strap up to 2.5 mm wide and 1 mm thick. The lock fits in the 15 × 6.4 × 5.2 mm rear recess. |

Use anchors and screw lengths matched to the wall and finished load. Check for utilities before drilling. This is an indoor vertical wall mount with no anti-lift lock. Keep it away from impact and overhead positions. Test on a scrap board or low on the wall first. Inspect for cracks or sagging bridges, check both screws engage securely, and support the controller and cord separately.

## Printing and assembly

- The [five fit samples](Fit_test/) include the actual keyhole, the cord exit and three matching short sections for the shell, reflector and lens. Lift the screw test off the bed and hold its wide opening below the narrow slot for testing.
- Print the flat rear surface against the bed. Preview the 9.6 mm bridge over each screw pocket. Avoid trapped supports. If needed, correct first-layer flare and tune bridging with the sample before printing the shell.
- Feed the unconnected end of the power lead through the bottom slot before soldering. Secure the jacket with a miniature tie, trim the tail flush, and place the lock entirely inside the rear recess. Smooth any rough edges and fan the insulated conductors flat toward run 1.
- Follow the [front and rear wiring maps](Bench_maps_A4.pdf). Bond the tray and diffuser in the shell with neutral-cure silicone rated for the printed materials. Let it cure fully and check that both inserts are secure before hanging. The screws support the black shell directly.

![Exploded CAD view of the diffuser, reflector and wall shell](exploded.png)

## Light and power

Use 5 V WS2812B RGB tape with one pixel per cut interval, 60 pixels per metre and a bare 10 mm backing. Verify the strip can bend to a 20 mm radius in its flexible direction. The light uses 78 pixels, or 1.30 m of strip, in six 13-pixel runs. Buy extra for the fit sample, splices and mistakes. Fit the LEDs facing across the channel, following the illustrated maps.

Use the 5 V, 3 A supply, 2 A fuse, controller and cable ratings in the guide. Use a controller with a suitable level-shifted data output. Set WLED's current limit to **850 mA** before connecting the strip. Leave the limiter on. The strip alone could draw about 4.7 A at unrestricted white. Keep mains voltage outside the print. Unplug before soldering or moving wires.

For a simple glow, keep one WLED segment spanning all 78 pixels. Try a dim warm white. For a coordinated effect traveling from the center outward, create six segments and apply the same directional effect to each. WLED stop indices are exclusive.

| Run | Start | Stop | Reverse for outward motion |
| --- | ---: | ---: | --- |
| 1 | 0 | 13 | Yes |
| 2 | 13 | 26 | No |
| 3 | 26 | 39 | Yes |
| 4 | 39 | 52 | No |
| 5 | 52 | 65 | Yes |
| 6 | 65 | 78 | No |

See the [WLED documentation](https://kno.wled.ge/) for controller setup and presets.

## Editing and verification

The [STEP assembly](CAD/Blossom_wall.step) contains three solids. Coordinates are +Y up and +Z toward the viewer. The back surface sits at Z = −7.4 mm in CAD, with the original optical parts at the same positions as in the desk lamp. The STLs are on the print plane. Screws, anchors, cord and electronics are supplied by the builder.

Use Python 3.12 in a virtual environment to regenerate the files in a copy of this project. The generator overwrites the STEP and STL exports. The templates and illustrations refer to the supplied revision. If you change dimensions, recheck the mount, cable fit, template and LED routing.

```sh
python -m pip install -r Source/requirements.txt
python Source/model.py
python Source/check.py
```

[Verification results](Source/verification.txt) cover the exported meshes, STEP bodies, keyhole geometry, cord entry, LED positions and wire paths. The screw pockets stop 1.8 mm below the wiring cavity. These are geometric checks. The print, wall fastening, load capacity, lighting, heat and adhesive retention have not been physically tested.

## Mark and attribution

Independent prototype inspired by [Martin Woodward’s Octolamp](https://github.com/martinwoodward/octolamp). OpenAI owns the Blossom mark. Its [brand guidelines](https://openai.com/brand/) restrict use on tangible merchandise. No trademark rights or endorsement are included. Review the guidelines and seek permission for any restricted use.
