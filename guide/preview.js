// Offline optical preview. The light maps come from the STL ray trace in tools/optics.
(() => {
  const panel = document.getElementById('simulation');
  const canvas = panel.querySelector('canvas');
  const context = canvas.getContext('2d');
  if (!context || !window.blossomLightMaps) return;
  const inputs = panel.querySelectorAll('input');
  const frame = context.createImageData(canvas.width, canvas.height);
  let petals, selected, fields, pending;

  // Each PNG carries three independent channels of square-root encoded radiance.
  async function decode(data) {
    const img = new Image();
    img.src = 'data:image/png;base64,' + data;
    await img.decode();
    const buffer = document.createElement('canvas');
    buffer.width = img.width;
    buffer.height = img.height;
    const ctx = buffer.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const bytes = ctx.getImageData(0, 0, img.width, img.height).data;
    return Float32Array.from(bytes, v => 2 * (v / 255) ** 2);
  }

  // WLED 16.0.1, default RGB gamma, master 20 and full segment brightness.
  function drive(hex) {
    const rgb = hex.match(/../g).map(x => Math.round(255 * (parseInt(x, 16) / 255) ** 2.2));
    const threshold = (Math.max(...rgb) >> 2) + 1;
    return rgb.map(g => (((g * 20 + 127) >> 8) | Number(g > threshold)) * 1.55 / 21);
  }

  const encode = Float32Array.from({length: 4097}, (_, i) => 255 * (i / 4096) ** (1 / 2.2));
  function display(value, peak) {
    return encode[Math.min(4096, Math.round(4096 * value / (1 + .5 * value + .145 * peak)))];
  }

  function draw() {
    pending = null;
    if (!fields || !petals) return;
    const wall = document.getElementById('sim-wall').checked;
    const solo = document.getElementById('sim-solo').checked;
    const ambient = document.getElementById('sim-bright').checked ? 2.3 : .38;
    const [room, abc, def] = fields[Number(wall)];
    const lights = petals.map((p, i) => p.on && (!solo || selected === i) ? drive(p.col[0]) : [0,0,0]);
    const out = frame.data;
    for (let i = 0; i < out.length; i += 4) {
      let r = room[i] * ambient, g = room[i+1] * ambient, b = room[i+2] * ambient;
      for (let j = 0; j < 6; j++) {
        const incident = j < 3 ? abc[i+j] : def[i+j-3];
        r += incident * lights[j][0];
        g += incident * lights[j][1];
        b += incident * lights[j][2];
      }
      const peak = Math.max(r, g, b);
      out[i] = display(r, peak);
      out[i+1] = display(g, peak);
      out[i+2] = display(b, peak);
      out[i+3] = 255;
    }
    context.putImageData(frame, 0, 0);
    const target = 'Petal ' + (selected + 1);
    document.getElementById('sim-target').textContent = target + ' only';
    const lit = petals.map((p, i) => p.on && (!solo || i === selected) ?
      'Petal ' + (i+1) + ' #' + p.col[0] : '').filter(Boolean);
    canvas.setAttribute('aria-label', [wall ? 'Wall lamp' : 'Desk lamp',
      ambient > 1 ? 'brighter room' : 'dim room', ...(lit.length ? lit : ['all petals off'])].join(', '));
    panel.hidden = false;
  }

  function schedule() {
    if (!pending) pending = requestAnimationFrame(draw);
  }
  inputs.forEach(input => input.addEventListener('change', schedule));
  window.previewBlossom = (state, index) => {
    petals = state;
    selected = index;
    schedule();
  };
  Promise.all(['desk', 'wall'].map(view => Promise.all(window.blossomLightMaps[view].map(decode))))
    .then(result => { fields = result; schedule(); })
    .catch(() => { panel.hidden = true; }); // The map and WLED export work independently.
})();
