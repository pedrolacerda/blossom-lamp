// Offline WLED 16.0.1 reference. Nothing here communicates with the controller.
(() => {
  const $ = id => document.getElementById(id);
  const runs = Array.from(document.querySelectorAll('#segments tbody tr'), row => {
    const [, id, start, stop, , reverse] = Array.from(row.cells, c => c.textContent.trim());
    return {id: Number(id), start: Number(start), stop: Number(stop), rev: reverse === 'Yes'};
  });

  // An effect's slider defaults can depend on the previous scene. Supply them explicitly.
  const solid = {fx: 0, pal: 0};
  const effects = {
    openai: solid,
    aurora: {fx: 38, pal: 4, sx: 24, ix: 128},
    relax: {fx: 2, pal: 2, sx: 32},
    rainbow: {fx: 9, pal: 11, sx: 32, ix: 128},
    sunset: {fx: 65, pal: 4, sx: 0, ix: 120, c1: 0, o1: false, o2: false, o3: true},
    nightlight: solid
  };
  const defaults = {grp: 1, spc: 0, of: 0, mi: false, frz: false, on: true, bri: 255, sel: true};

  // Always show the text so a browser without clipboard permission works offline too.
  function command(container, title, hint) {
    const box = document.createElement('details');
    box.className = 'screen wled-command';
    const label = document.createElement('summary');
    label.textContent = title;
    const description = document.createElement('p');
    description.textContent = hint;
    const field = document.createElement('textarea');
    field.readOnly = true;
    field.rows = 3;
    field.setAttribute('aria-label', title);
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.textContent = 'Copy JSON';
    const result = document.createElement('span');
    result.setAttribute('role', 'status');
    copy.addEventListener('click', async () => {
      const text = field.value;
      try {
        await navigator.clipboard.writeText(text);
        if (field.value === text) result.textContent = 'Copied to clipboard.';
      } catch {
        field.focus();
        field.select();
        result.textContent = 'Text selected. Use Copy on your device.';
      }
    });
    box.append(label, description, field, copy, result);
    container.append(box);
    return (value, heading) => {
      if (heading) {
        label.textContent = heading;
        field.setAttribute('aria-label', heading);
      }
      field.value = JSON.stringify(value);
      result.textContent = '';
    };
  }

  function wholeLamp(bri, settings) {
    const span = {...defaults, id: 0, start: 0, stop: 78, rev: false, ...settings};
    // WLED disables ranges absent from a full saved preset with stop=0.
    const clearOthers = runs.slice(1).map(({id}) => ({id, stop: 0}));
    return {on: true, bri, mainseg: 0, seg: [span, ...clearOthers]};
  }

  const recipes = {};
  for (const card of document.querySelectorAll('.recipe')) {
    const name = card.querySelector('h3').textContent;
    const colors = Array.from(card.querySelectorAll('code:not(.alternative)'), c => c.textContent);
    for (const code of card.querySelectorAll('code')) code.style.setProperty('--chip', '#' + code.textContent);
    const settings = {...effects[card.id]};
    if (colors.length) settings.col = colors;
    const state = wholeLamp(Number(card.dataset.master), settings);
    recipes[card.dataset.preset] = {n: name, ...state};
    const show = command(card, name + ' · WLED command',
      'For the 78-LED lamp only. Recall turns it on, sets the master level and replaces segments 0–5 with one span. In + Preset, clear Use current state, paste into API command and save to an unused ID. Keep Apply at boot off.');
    show(state);
  }

  const face = document.querySelector('.petal-face');
  const paths = [...face.querySelectorAll('use')];
  const buttons = [...face.querySelectorAll('button')];
  const color = $('petal-color');
  const power = $('petal-power');
  if (runs.length !== 6 || paths.length !== 6 || buttons.length !== 6) return;
  const initial = paths.map(path => path.getAttribute('stroke'));
  const sendAll = command($('petal-commands'), 'All six petals · WLED command',
    'For the 78-LED lamp only. Check the 850 mA limit in WLED first. Includes all six colors and on/off choices. Recall replaces segments 0–5 and turns on the lamp at master 20. Use the API command steps on page 23.');
  const sendOne = command($('petal-commands'), 'Selected petal only · WLED command',
    'Recall Six petals first. This sets the numbered segment’s color, power and Solid effect, keeping the other rows and brightness intact. It targets the specified ID even if another row is selected. Save with the page 23 API command steps.');
  let selected = 2;
  let petals;

  function sixPetals(states) {
    const seg = runs.map((run, i) => ({...defaults, ...run, n: 'Petal ' + (i + 1), ...states[i]}));
    return {on: true, bri: 20, mainseg: 0, seg};
  }

  // IDs 1 and 2 match the original manual. WLED reserves the first empty entry.
  function presetLibrary() {
    const amber = 'FFA55A';
    const wipe = {fx: 3, sx: 32, ix: 128, pal: 2, col: [amber, '000000']};
    const library = {
      0: {},
      1: {n: 'Warm desk', ...wholeLamp(20, {...solid, col: [amber]})},
      2: {n: 'Outward', ...sixPetals(runs.map(() => wipe))},
      ...recipes,
      10: {n: 'Six petals', ...sixPetals(petals)}
    };
    // Match WLED's exclusive selection. Keep bounds, effects and brightness untouched.
    const select = target => runs.map(({id}) => ({id, sel: target === null || target === id}));
    for (const {id} of runs) {
      const number = id + 1;
      library[11 + id] = {n: 'Edit petal ' + number, ql: 'P' + number, mainseg: id, seg: select(id)};
      library[21 + id] = {n: 'Toggle petal ' + number, seg: {id, on: 't'}};
    }
    library[17] = {n: 'Edit all petals', ql: 'P*', mainseg: 0, seg: select(null)};
    return library;
  }

  function downloadLibrary() {
    // Use WLED's compact file format, including no spaces between keys and objects.
    const file = new Blob([JSON.stringify(presetLibrary())], {type: 'application/json'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = 'presets.json';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  }

  function render() {
    const run = runs[selected];
    const current = petals[selected];
    const hex = current.col[0];
    buttons.forEach((button, i) => {
      button.setAttribute('aria-pressed', String(selected === i));
      button.setAttribute('aria-label', 'Petal ' + (i+1) + ', ' + (petals[i].on ? petals[i].col[0] : 'off'));
      paths[i].style.stroke = petals[i].on ? '#' + petals[i].col[0] : '#41534f';
    });
    $('petal-name').textContent = 'Petal ' + (selected + 1) + ' · Segment ' + run.id;
    $('petal-range').textContent = 'Start ' + run.start + ' · Stop ' + run.stop + ' · Count 13';
    $('petal-direction').textContent = 'Pixels ' + run.start + '–' + (run.stop - 1) + ' · Reverse ' + (run.rev ? 'on' : 'off');
    color.value = '#' + hex;
    $('petal-hex').value = hex;
    power.textContent = current.on ? 'Petal on' : 'Petal off';
    power.setAttribute('aria-pressed', String(current.on));
    window.previewBlossom?.(petals, selected);
    sendAll(sixPetals(petals));
    sendOne({seg: [current]}, 'Petal ' + (selected + 1) + ' only · WLED command');
  }

  function reset() {
    selected = 2;
    petals = initial.map((value, i) => ({id: runs[i].id, ...solid, on: true, col: [value.slice(1).toUpperCase()]}));
    render();
  }

  buttons.forEach((button, i) => {
    const select = () => { selected = i; render(); };
    button.addEventListener('click', select);
    paths[i].addEventListener('click', select);
  });
  color.addEventListener('input', () => {
    petals[selected].col[0] = color.value.slice(1).toUpperCase();
    petals[selected].on = true;
    render();
  });
  power.addEventListener('click', () => {
    petals[selected].on = !petals[selected].on;
    render();
  });
  $('petal-reset').addEventListener('click', reset);
  $('download-library').addEventListener('click', downloadLibrary);
  reset();
  $('petal-commands').hidden = false;
  document.querySelector('.petal-editor').hidden = false;
  $('petals').classList.add('interactive');
})();
