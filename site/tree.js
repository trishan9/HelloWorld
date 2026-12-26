// One name, one tree: the same letters always grow the same shape.
const KINDS = {
  cherry: { name: 'Himalayan cherry', latin: 'Prunus cerasoides', leaves: ['#f7a8c4', '#fbc6d8', '#ef7fa8', '#ffe1ea'], bark: '#6b4436', spread: .5, lean: .1, size: 1 },
  chilaune: { name: 'Chilaune', latin: 'Schima wallichii', leaves: ['#1f9d5a', '#35c573', '#0f7c46', '#7be495'], bark: '#5a4632', spread: .4, lean: .06, size: 1.12, bloom: '#fffbe8' },
  gurans: { name: 'Rhododendron', latin: 'Rhododendron arboreum', leaves: ['#1c7f4b', '#2ea866', '#e4364f', '#ff6170'], bark: '#70503d', spread: .58, lean: .16, size: .92 },
};
const dice = text => {
  let h = 2166136261;
  for (const c of text.toLowerCase()) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => { h = h + 0x6d2b79f5 | 0; let t = Math.imul(h ^ h >>> 15, 1 | h); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
};
// Returns SVG for a tree about 300 wide and 320 high, standing on y = 0. `age` runs from 0 to 1.
function grow(name, kind = 'cherry', age = 1) {
  const k = KINDS[kind] || KINDS.cherry, roll = dice(`${name}/${kind}`), wood = [], leaf = [[], [], []];
  const levels = Math.round(3 + 4 * age), size = (.28 + .72 * age) * k.size;
  const limb = (x, y, angle, length, width, level) => {
    const bend = angle + (roll() - .5) * .5, mx = x + Math.cos(angle) * length * .5, my = y + Math.sin(angle) * length * .5;
    const ex = mx + Math.cos(bend) * length * .5, ey = my + Math.sin(bend) * length * .5, thin = width * .68;
    const nx = -Math.sin(bend), ny = Math.cos(bend), sx = -Math.sin(angle), sy = Math.cos(angle), f = n => n.toFixed(1);
    wood.push(`M${f(x + sx * width / 2)} ${f(y + sy * width / 2)}Q${f(mx + nx * width * .42)} ${f(my + ny * width * .42)} ${f(ex + nx * thin / 2)} ${f(ey + ny * thin / 2)}L${f(ex - nx * thin / 2)} ${f(ey - ny * thin / 2)}Q${f(mx - nx * width * .42)} ${f(my - ny * width * .42)} ${f(x - sx * width / 2)} ${f(y - sy * width / 2)}Z`);
    if (level <= 2) for (let i = 0; i < 3; i++) {
      const r = (5 + roll() * 9) * (.55 + .45 * age), px = ex + (roll() - .5) * 26 * size, py = ey + (roll() - .5) * 22 * size;
      leaf[Math.min(2, Math.floor(roll() * 3))].push(`<circle cx="${f(px)}" cy="${f(py)}" r="${f(r)}" fill="${k.leaves[Math.floor(roll() * k.leaves.length)]}"/>`);
      if (k.bloom && roll() < .22) leaf[2].push(`<circle cx="${f(px + 3)}" cy="${f(py - 3)}" r="2.6" fill="${k.bloom}"/>`);
    }
    if (level <= 0) return;
    const arms = roll() < .34 ? 3 : 2;
    for (let i = 0; i < arms; i++) {
      const side = arms === 2 ? (i ? 1 : -1) : i - 1;
      limb(ex, ey, bend + side * (k.spread + (roll() - .5) * .34) - (bend + Math.PI / 2) * .12, length * (.7 + roll() * .16), thin, level - 1);
    }
  };
  limb(0, 0, -Math.PI / 2 + (roll() - .5) * k.lean, 78 * size, 17 * size, levels - 2);
  return `<path d="${wood.join('')}" fill="${k.bark}"/><g class="sway a" opacity=".82">${leaf[0].join('')}</g><g class="sway b" opacity=".9">${leaf[1].join('')}</g><g class="sway c">${leaf[2].join('')}</g>`;
}
// How long it has stood, in words.
function stood(planted, now = new Date()) {
  const days = Math.max(0, Math.floor((now - new Date(`${planted}T00:00:00Z`)) / 864e5)), many = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
  if (days < 60) return many(days, 'day');
  if (days < 730) return many(Math.floor(days / 30.44), 'month');
  return many(Math.floor(days / 365.25), 'year');
}
