"use strict";

const byId = id => document.getElementById(id);
const data = JSON.parse(byId("data").textContent);
const train = data.train.map(unpack);
const test = data.test.map(unpack);
const grid = byId("grid");
const offsets = document.querySelectorAll("[data-dx]");
const figures = [];
const blank = () => Array(64).fill(0);
let index = 0;
let dx = 0;
let drawing = false;
let sketch = blank();
let historyStack = [];
let lastPoint = null;

function paint(canvas, pixels) {
  const ctx = canvas.getContext("2d");
  const size = canvas.width;
  const step = size / 9;
  const gap = step * 0.08;
  ctx.fillStyle = "#102932";
  ctx.fillRect(0, 0, size, size);
  pixels.forEach((ink, i) => {
    const v = ink / 16;
    ctx.fillStyle = "rgb(" + [24 + v * 124, 54 + v * 193, 63 + v * 138].join() + ")";
    ctx.fillRect((i % 8 + 0.5) * step, (Math.floor(i / 8) + 0.5) * step,
                 step - gap, step - gap);
  });
}

for (let i = 0; i < data.k; i++) {
  const figure = document.createElement("figure");
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 162;
  canvas.setAttribute("aria-hidden", "true");
  const caption = document.createElement("figcaption");
  figure.append(canvas, caption);
  byId("neighbors").append(figure);
  figures.push({ canvas, caption });
}

function render() {
  const sample = test[index];
  const input = shift(drawing ? sketch : sample.pixels, dx);
  const answer = classify(input, train, byId("align").checked, data.k);
  paint(grid, input);
  grid.setAttribute("aria-label", drawing ? "Drawing pad" : "Handwritten " + sample.label);
  grid.classList.toggle("active", drawing);
  byId("prompt").hidden = !drawing || sketch.some(Boolean);
  byId("number").textContent = "Image " + (index + 1) + " of " + test.length;
  byId("pager").hidden = drawing;
  byId("tools").hidden = !drawing;
  byId("undo").disabled = !historyStack.length;
  byId("clear").disabled = !sketch.some(Boolean);
  byId("draw").setAttribute("aria-pressed", String(drawing));
  byId("sample").setAttribute("aria-pressed", String(!drawing));
  for (const b of offsets) b.setAttribute("aria-pressed", String(Number(b.dataset.dx) === dx));

  const wrong = !drawing && answer && answer.guess !== sample.label;
  byId("guess").parentNode.classList.toggle("wrong", Boolean(wrong));
  byId("guess").textContent = answer ? answer.guess : "–";
  byId("status").textContent = !answer ? "Waiting for ink" : drawing ? "Model prediction" :
    (wrong ? "Miss" : "Correct") + " · actual digit " + sample.label;
  byId("vote").textContent = answer ?
    answer.count + " of " + data.k + " neighbors voted for " + answer.guess + "." :
    "Draw a digit or return to the center.";
  figures.forEach(({ canvas, caption }, i) => {
    const item = answer?.nearest[i];
    paint(canvas, item ? train[item.index].pixels : blank());
    const details = document.createElement("small");
    details.textContent = item ? Math.sqrt(item.d2).toFixed(1) : "–";
    details.title = "Euclidean distance";
    caption.replaceChildren(item ? String(item.label) : "–", details);
  });
}

function showTest(nextIndex) {
  lastPoint = null;
  index = (nextIndex + test.length) % test.length;
  drawing = false;
  render();
}

byId("draw").onclick = () => { drawing = true; dx = 0; render(); };
byId("sample").onclick = () => showTest(index);
byId("align").onchange = render;
byId("prev").onclick = () => showTest(index - 1);
byId("next").onclick = () => showTest(index + 1);
byId("reset").onclick = () => {
  dx = 0;
  byId("align").checked = false;
  showTest(0);
};
byId("error").onclick = () => {
  const mode = byId("align").checked ? "aligned" : "plain";
  const errors = data.runs[mode + "_" + dx].errors;
  showTest(errors.find(i => i > index) ?? errors[0]);
};
for (const button of offsets) {
  button.onclick = () => { dx = Number(button.dataset.dx); render(); };
}

function point(event) {
  const rect = grid.getBoundingClientRect();
  return [(event.clientX - rect.left) * 9 / rect.width - 1,
          (event.clientY - rect.top) * 9 / rect.height - 1];
}

// A soft brush fills neighboring cells in proportion to their distance.
function ink(x, y) {
  for (let i = 0; i < 64; i++) {
    const radius = Math.hypot(i % 8 - x, Math.floor(i / 8) - y);
    const amount = Math.min(16, Math.round((1.12 - radius) * 19));
    sketch[i] = Math.max(sketch[i], amount);
  }
}

grid.onpointerdown = event => {
  if (!drawing || !event.isPrimary || event.button !== 0) return;
  grid.setPointerCapture(event.pointerId);
  historyStack.push(sketch.slice());
  dx = 0;
  lastPoint = point(event);
  ink(...lastPoint);
  render();
};
grid.onpointermove = event => {
  if (!lastPoint || !event.isPrimary) return;
  const [x, y] = point(event);
  const [a, b] = lastPoint;
  const steps = Math.ceil(Math.hypot(x - a, y - b) * 5);
  for (let i = 1; i <= steps; i++) {
    ink(a + (x - a) * i / steps, b + (y - b) * i / steps);
  }
  lastPoint = [x, y];
  render();
};
grid.onpointerup = grid.onpointercancel = grid.onlostpointercapture = () => { lastPoint = null; };
byId("undo").onclick = () => { sketch = historyStack.pop() || blank(); dx = 0; render(); };
byId("clear").onclick = () => { historyStack.push(sketch); sketch = blank(); dx = 0; render(); };

for (const [offset, name] of [[0, "Original"], [-1, "One left"], [1, "One right"]]) {
  const row = document.createElement("div");
  row.className = "group";
  const label = document.createElement("span");
  label.textContent = name;
  row.append(label);
  for (const mode of ["plain", "aligned"]) {
    const correct = data.runs[mode + "_" + offset].correct;
    const value = (100 * correct / test.length).toFixed(2) + "%";
    const bar = document.createElement("div");
    bar.className = "bar " + mode;
    bar.setAttribute("aria-label", mode + " " + correct + " of " + test.length);
    const track = document.createElement("div");
    track.className = "track";
    const fill = document.createElement("div");
    fill.className = "fill";
    fill.style.width = value;
    const score = document.createElement("span");
    score.className = "score";
    score.textContent = value;
    track.append(fill);
    bar.append(track, score);
    row.append(bar);
  }
  byId("bars").append(row);
}
render();
