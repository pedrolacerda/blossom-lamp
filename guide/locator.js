// Local reference only. SVG fragments select the corresponding rail.
const map = document.getElementById("frontmap");
const controls = document.querySelector(".interact");
const buttons = controls.querySelectorAll("button");
const readout = document.getElementById("readout");
const all = readout.textContent;
function locate(n) {
  map.src = "guide/rails.svg" + (n ? "#r" + n : "");
  buttons.forEach(b => b.setAttribute("aria-pressed", String(Number(b.dataset.run) === n)));
  const start = 13 * (n - 1);
  const direction = n % 2 ? "outer to inner" : "inner to outer";
  const previous = n === 1 ? "controller DATA" : "run " + (n - 1) + " DOUT";
  const next = n === 6 ? "Insulate the final pads." : "Link DOUT to run " + (n + 1) + " DIN.";
  readout.textContent = n ? "Run " + n + " · " + direction + " · pixels " + start + "–" + (start + 12) +
    ". Feed DIN from " + previous + ". " + next : all;
}
controls.hidden = false;
buttons.forEach(b => b.addEventListener("click", () => locate(Number(b.dataset.run))));
window.addEventListener("beforeprint", () => locate(0));
