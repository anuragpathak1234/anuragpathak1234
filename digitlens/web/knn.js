"use strict";

// A compact row stores one label, then 64 base-17 digits (ink from 0 to 16).
function unpack(row) {
  return { label: Number(row[0]), pixels: Array.from(row.slice(1), x => parseInt(x, 17)) };
}

function shift(pixels, dx) {
  const moved = Array(64).fill(0);
  for (let i = 0; i < 64; i++) {
    const newCol = (i % 8) + dx;
    if (newCol >= 0 && newCol < 8) moved[i + dx] = pixels[i];
  }
  return moved;
}

function distance(a, b) {
  let sum = 0;
  for (let i = 0; i < 64; i++) sum += (a[i] - b[i]) ** 2;
  return sum;
}

function classify(input, train, align, k) {
  if (!input.some(Boolean)) return null;
  const views = align ? [input, shift(input, -1), shift(input, 1)] : [input];
  const nearest = [];
  train.forEach((sample, index) => {
    let d2 = Infinity;
    for (const view of views) d2 = Math.min(d2, distance(view, sample.pixels));

    // Only the k best matches matter. Keep earlier rows first on distance ties.
    if (nearest.length === k && d2 >= nearest[k - 1].d2) return;
    let position = nearest.length;
    while (position > 0 && nearest[position - 1].d2 > d2) position--;
    nearest.splice(position, 0, { index, d2, label: sample.label });
    if (nearest.length > k) nearest.pop();
  });
  const votes = Array(10).fill(0);
  for (const match of nearest) votes[match.label]++;
  const count = Math.max(...votes);
  return { guess: votes.indexOf(count), count, nearest };
}

if (typeof module !== "undefined") module.exports = { unpack, shift, classify };
