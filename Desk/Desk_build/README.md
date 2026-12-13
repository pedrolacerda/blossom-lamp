# Blossom desk lamp

**[Assembly and operating manual](../../Manual.pdf)** · [Interactive LED map](../../Manual.html#rails) · [WLED controls](../../Manual.html#operate)

Read pages 5–14 before wiring. Try two spare pixels first and check the 850 mA limiter. Follow the desk cable route on page 10 and seat the stand on page 15. Print page 22 as a bench checklist. Open the HTML links from the extracted project in a browser.

![CAD render of the assembled desk lamp](lamp.png)

**Start with [the illustrated build guide](Build_guide.pdf)** and print the three small parts in `Fit_test/` before committing to the full build. They form one short section of the lamp. A pair of spare pixels lets you compare filaments and see how much light comes through the 1.2 mm face.

The lamp is 204 × 204 × 27.2 mm. It stands 210 mm high on the included 112 × 74 mm foot. The 200 mm illuminated face follows OpenAI’s Blossom outline, with six open petals and a through-hole at the center. The black housing keeps a narrow border around all seven openings.

## Files

| File or folder | Use |
| --- | --- |
| [Build_guide.pdf](Build_guide.pdf) | Shopping list, slicer settings, wire routing, power, WLED setup and assembly |
| [Bench_maps_A4.pdf](Bench_maps_A4.pdf) | Front and rear wiring maps at actual size on A4. Check the 50 mm scale bar. |
| [Fit_test](Fit_test/) | Three matching pieces cut from the top arc. These are optional samples. |
| [STL](STL/) | Print one of each part separately in the supplied orientation, in mm at 100%. The diffuser prints face down so it looks mirrored on the bed. |
| [CAD/Blossom.step](CAD/Blossom.step) | Editable four-solid assembly in place. The electronics and wires are omitted. |
| [Source](Source/) | CadQuery generator, requirements, geometry checks and results |
| [lamp.png](lamp.png) and [exploded.png](exploded.png) | Renders of the exported meshes. Light and cord are illustrative. |

![The diffuser, reflector and shell in assembly order](exploded.png)

## What changed from the Octolamp

The [Octolamp by Martin Woodward](https://github.com/martinwoodward/octolamp) inspired the three-layer construction, side lighting and WLED control. All part geometry here was built anew. A continuous ribbon would have to cross itself or fold at the Blossom junctions. Six equal pieces fit the curved guides and link through five three-wire jumpers behind the tray. A small external WLED controller keeps the apertures open. Removable dabs of plastic-safe, neutral-cure silicone hold the inserts in their slip fit. The supplied stand cradles the two lowest lobes.

The shell has a rear 8.4 × 5.8 mm cord opening with two tie slots. Choose a flexible low-voltage lead that passes through the slot and fits under the tray. Aim for a jacket no thicker than 3.5 mm so the cable tie also fits in the recess. Strip the outer jacket inside the housing after the tie and lay the insulated conductors side by side. Keep the connector outside. Round any rough edges and check strain relief.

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

The STEP file is in assembly coordinates with +Y up and +Z toward the viewer. In a copy of this project, use Python 3.12 in a virtual environment to rebuild. The generator overwrites the corresponding STEP and STL exports. The PDFs and renders describe the supplied revision.

```sh
python -m pip install -r Source/requirements.txt
python Source/model.py
python Source/check.py
```

The main parameters are at the top of `model.py`. Adjust `CLEAR` to tune the per-side slip fit, keeping enough black wall thickness. If changing overall size, recheck the stand, cable entry, curvature, strip pitch, port positions and clearances. Scaling the STLs alone will change the LED fit.

[Verification results](Source/verification.txt) cover the saved STEP solids, STLs, mating profiles, LED positions and wire routes. The face uses tangent lines and circular arcs fitted to the [published Blossom vector](https://cdn.openai.com/brand/openai-logos.zip). At full size the sampled front outline of the diffuser was within 0.02 mm of the reference. This is a digital comparison. Printer tolerances, hardware fit, illumination, adhesive retention, stability and heat still need physical testing.

## Mark and attribution

Independent prototype inspired by the Octolamp. OpenAI owns the Blossom mark. Its [brand guidelines](https://openai.com/brand/) restrict use on tangible merchandise. No trademark rights or endorsement are included. Review the guidelines and seek permission for any restricted use.
