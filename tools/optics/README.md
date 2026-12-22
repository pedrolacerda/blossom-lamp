# Simulating the printed diffuser

[View the color comparison](../../README.md#petal-color-preview) · [Change the colors in the manual](https://pedrolacerda.github.io/blossom-lamp/Manual.html#petals)

The aim is to show where each strip lights the face and where adjacent colors can mix. All views use a shared exposure. The reference is the steady **Six petals** state in [presets.json](../../presets.json). A physical build has yet to be measured.

## How the preview works

1. [trace.py](trace.py) reads the printed reflector and diffuser meshes and uses the station function in the [CAD model](../../Desk/Desk_build/Source/model.py) to place 13 side-facing emitters at 60 LEDs per metre. Each emitter sits at the middle of the 11.4 mm rail height and 3.2 mm inward from the adhesive. The reference run is P1, viewed from the front.
2. The model samples 3.84 million cosine-weighted paths across the 13 emitters. It traces up to 18 surface interactions against the triangles. It assumes diffuse reflection of 84% at the white tray and 50% inside the cap. Light reaching the inner face contributes to the display. The calculation drops light escaping through the sides and wire slots. It omits detailed LED packaging, tape, glue and solder.
3. The front face uses an approximate scattering blur with a 1.15 mm standard deviation and a weaker 2.8 mm component. The model normalizes this field once, then rotates it in 60° steps for the six identical rails. Both lamp builds use the same reflector and 1.2 mm diffuser. Reversing data direction on alternating runs has no effect on a solid color.
4. [stage.py](stage.py) assembles each lamp from the STL files in Blender Cycles. One pass captures the unlit room. Two more capture six independent light contributions using the three channels of neutral materials. This includes the desk surface, case, shadows and reflected light. [bake.py](bake.py) reduces sampling noise and adds a small lens glow.
5. The renderer estimates channel drive with WLED 16.0.1 color gamma 2.2, brightness gamma off, full segment brightness and master 20. It adds light in linear space before tone mapping and display encoding. [preview.js](../../guide/preview.js) performs the same calculation locally using half-resolution fields in [optic-data.js](../../guide/optic-data.js). Dim and Bright scale only the lighting of the simulated room. Neither changes preset values.

The reflectance, scattering, exposure and room lighting are illustrative assumptions. The simulation cannot predict lux, exact hues, temperature or safe current. Compare your strip behind the printed diffuser sample before choosing a filament. Keep the physical fuse and WLED limiter described in the [manual](../../Manual.html#settings).

## Rebuild the illustrations

The supplied renders and offline planner need no extra software. For regeneration, use Python 3.12 on Linux with Blender 4.3.2 on the path. These commands run from the repository root. They write temporary radiance fields under the ignored build directory and replace the generated assets in `guide/colors/` and `guide/optic-data.js`.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/optics/requirements.txt
mkdir -p build/optics
python tools/optics/trace.py build/optics 32
blender --background --factory-startup -t 4 -P tools/optics/stage.py -- build/optics desk 1152 12
blender --background --factory-startup -t 4 -P tools/optics/stage.py -- build/optics wall 1152 9
python tools/optics/bake.py build/optics desk wall
python tools/verify.py
```

Keep the 1152 × 960 render size for the 576 × 480 preview. The last number in the trace command sets the count of 120,000-ray batches. The last number in each Blender command is the sample count. All three Python scripts use local geometry and data.
