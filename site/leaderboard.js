const data = JSON.parse($('#data').textContent);
const monthName = m => new Date(`${m}-15T00:00:00Z`).toLocaleDateString('en', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const xml = t => t.replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const face = p => `https://avatars.githubusercontent.com/u/${p.id}?v=4&s=240`;

// Rankings for all time or one month. Rows glide to their new place.
{
  const list = $('.ranks'), rows = $$('.rank', list), places = $('.places'), more = $('.more'), quiet = $('.quiet-month'), head = $('.table .head');
  const people = rows.map(r => ({ row: r, ...data.people[r.dataset.at] }));
  let all = false, period = '';
  const count = (p, when) => Object.entries(p.months).reduce((s, [m, [a, b]]) => !when || m === when ? [s[0] + a, s[1] + b] : s, [0, 0]);
  const roll = (el, to) => {
    if (calm) { el.textContent = to; return; }
    const from = +el.textContent || 0, start = performance.now();
    const step = t => { const k = Math.min(1, (t - start) / 600); el.textContent = Math.round(from + (to - from) * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  const show = () => {
    const before = new Map(people.map(p => [p, p.row.getBoundingClientRect().top]));
    const ranked = people.map(p => { const [merged, reviews] = count(p, period); return { p, merged, reviews, points: merged * 10 + reviews * 5 }; })
      .filter(r => r.points).sort((a, b) => b.points - a.points || b.merged - a.merged || a.p.login.localeCompare(b.p.login));
    const top = ranked[0]?.points || 1;
    people.forEach(p => { p.row.hidden = true; });
    ranked.forEach((r, i) => {
      const el = r.p.row; el.hidden = !all && i >= 12; list.append(el);
      $('.at', el).textContent = i + 1; $('.m', el).textContent = r.merged; $('.r', el).textContent = r.reviews; roll($('.p', el), r.points); el.style.setProperty('--w', r.points / top);
      if (!calm && !el.hidden) { const by = before.get(r.p) - el.getBoundingClientRect().top; if (by && Math.abs(by) < 1600) el.animate([{ transform: `translateY(${by}px)` }, { transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.16,1,.3,1)' }); }
    });
    more.hidden = ranked.length <= 12; more.textContent = all ? 'Show fewer' : `Show all ${ranked.length}`;
    quiet.hidden = head.hidden = false; quiet.hidden = !!ranked.length; head.hidden = !ranked.length;
    return ranked;
  };
  const podium = ranked => places.replaceChildren(...[1, 0, 2].filter(i => ranked[i]).map(i => {
    const { p, points, merged } = ranked[i], li = make('li', `place n${i + 1}`), a = make('a'), img = make('img');
    a.href = `https://github.com/${p.login}`; img.src = face(p); img.alt = ''; img.width = img.height = 240;
    a.append(img, make('b', '', p.login)); li.append(a, make('span', '', `${merged} merged`)); const step = make('div', 'step'); step.append(make('i', '', i + 1), make('em', '', `${points} points`)); li.append(step); return li;
  }));
  podium(show());
  more.addEventListener('click', () => { all = !all; show(); if (!all) $('#board').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); });
  $$('.when button').forEach(b => b.addEventListener('click', () => { period = b.dataset.month; all = false; $$('.when button').forEach(o => o.setAttribute('aria-pressed', o === b)); show(); }));
}

// The tree card: drawn as one SVG, so it can be saved as a picture.
const treecard = t => {
  const k = KINDS[t.kind] || KINDS.cherry, planted = t.planted, age = planted ? Math.min(1, .45 + (Date.now() - new Date(planted)) / 864e5 / 3650) : 1;
  const small = t.login.length > 20 ? 32 : t.login.length > 13 ? 44 : 62;
  const say = (x, y, size, text, more = '') => `<text x="${x}" y="${y}" font-size="${size}" ${more}>${xml(text)}</text>`;
  const display = 'font-family="Bricolage, Trebuchet MS, sans-serif" font-weight="700"';
  const facts = planted ? [['Planted', new Date(planted).toLocaleDateString('en', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })], ['Standing for', stood(planted)], ['Place', t.place], ['Position', `${t.lat.toFixed(4)}° N, ${t.lng.toFixed(4)}° E`]] : [['Planted', 'After you make the top three'], ['Country', 'Nepal']];
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 750" font-family="Instrument, Helvetica, sans-serif"><defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e9ffd0"/><stop offset=".55" stop-color="#b9f6cf"/><stop offset="1" stop-color="#8fe9dc"/></linearGradient><linearGradient id="g2" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#3fcf7f"/><stop offset="1" stop-color="#0d6a43"/></linearGradient><clipPath id="g3"><rect width="1200" height="750" rx="36"/></clipPath></defs>
  <g clip-path="url(#g3)"><rect width="1200" height="750" fill="url(#g1)"/><circle cx="410" cy="190" r="86" fill="#fff" opacity=".55"/>
  <path d="M0 470 120 350l70 60 110-150 95 120 70-70 120 130 90-60 140 110 120-80 130 90 135-70v400H0z" fill="#fff" opacity=".62"/><path d="M0 560q180-90 380-40t420-10 400-30v300H0z" fill="#6fdc9c" opacity=".75"/><path d="M0 650q260-80 560-20t640-30v200H0z" fill="url(#g2)"/>
  <g transform="translate(275 660) scale(1.6)">${grow(t.login, t.kind, age)}</g>
  <g fill="#06331f">${say(640, 168, 27, planted ? 'This tree stands in the name of' : 'A tree like this could stand in the name of')}${say(638, 168 + small + 12, small, t.login, `${display} letter-spacing="-2"`)}
  ${say(640, 296, 30, k.name, 'font-weight="700"')}${say(640, 330, 23, k.latin, 'font-style="italic"')}
  ${facts.map(([a, b], i) => say(640, 400 + i * 48, 24, a) + say(800, 400 + i * 48, 24, b, 'font-weight="700"')).join('')}</g>
  <g fill="#fff">${say(640, 706, 24, planted ? `Top three of ${monthName(t.month)}. Thank you.` : 'Preview, not planted yet', 'font-weight="700"')}${say(1150, 706, 26, 'HelloWorld', `${display} text-anchor="end"`)}</g></g></svg>`;
};
const fontFace = async (family, file, weight) => { const blob = await (await fetch(file)).blob(); const url = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(blob); }); return `@font-face{font-family:${family};font-weight:${weight};src:url(${url})}`; };
const saveCard = async t => {
  const fonts = (await Promise.all([fontFace('Bricolage', 'fonts/bricolage-bold.ttf', 700), fontFace('Instrument', 'fonts/instrument-regular.ttf', 400), fontFace('Instrument', 'fonts/instrument-bold.ttf', 700)]).catch(() => [])).join('');
  const picture = treecard(t).replace('<defs>', `<style>${fonts}</style><defs>`).replace('<svg ', '<svg width="2400" height="1500" ');
  const img = new Image(); img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(picture)}`; await img.decode(); await new Promise(r => setTimeout(r, 120));
  const canvas = make('canvas'); canvas.width = 2400; canvas.height = 1500; canvas.getContext('2d').drawImage(img, 0, 0);
  const a = make('a'); a.href = canvas.toDataURL('image/png'); a.download = `helloworld-tree-${t.login}.png`; a.click();
};

{
  const form = $('.seed'), box = $('.treecard'), who = $('#who'), mail = $('.mail'), save = $('.save');
  const kind = () => form.elements.kind.value;
  let now;
  const pick = login => {
    const real = data.trees.find(t => t.login.toLowerCase() === login.toLowerCase() && t.planted);
    now = real || { login, kind: kind() };
    if (real) form.elements.kind.value = real.kind;
    mail.hidden = !(real && data.card_form);
    box.innerHTML = treecard(now); box.setAttribute('aria-label', `${now.planted ? 'Tree card' : 'Preview of a tree card'} for ${now.login}`);
    if (!calm) { box.classList.remove('up'); void box.offsetWidth; box.classList.add('up'); }
  };
  const clean = () => who.value.trim().replace(/^@/, '').replace(/[^\w-]/g, '').slice(0, 39);
  const asked = new URLSearchParams(location.search).get('tree');
  if (asked) who.value = asked.replace(/[^\w-]/g, '');
  pick(clean() || data.sample);
  let wait;
  who.addEventListener('input', () => { clearTimeout(wait); wait = setTimeout(() => pick(clean() || data.sample), 220); });
  form.addEventListener('change', e => { if (e.target.name === 'kind') pick(clean() || data.sample); });
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const email = form.elements.email;
    if (e.submitter?.value !== 'mail') return pick(clean() || data.sample);
    if (!email.value || !email.checkValidity()) { email.focus(); return; }
    e.submitter.disabled = true;
    const sent = await fetch(data.card_form, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ login: now.login, email: email.value }) }).then(r => r.ok, () => false);
    $('p', mail).textContent = sent ? 'Thank you. We check that it is yours, then send it.' : 'That did not work. Please try again later.';
    e.submitter.disabled = false;
  });
  save.addEventListener('click', async () => { save.disabled = true; save.textContent = 'Drawing it'; try { await saveCard(now); save.textContent = 'Saved'; } catch { save.textContent = 'Could not save it'; } setTimeout(() => { save.textContent = 'Download this card'; save.disabled = false; }, 1800); });
  if (!calm && matchMedia('(hover: hover)').matches) {
    const hold = $('.cardbox');
    hold.addEventListener('pointermove', e => { const r = hold.getBoundingClientRect(); box.style.transform = `perspective(1100px) rotateY(${((e.clientX - r.left) / r.width - .5) * 9}deg) rotateX(${(.5 - (e.clientY - r.top) / r.height) * 7}deg)`; });
    hold.addEventListener('pointerleave', () => { box.style.transform = ''; });
  }
}

// The forest: hills drawn once, then a plot for each month. A plot is empty until its tree is planted.
{
  const sky = $('.sky'), plots = $('.plots'), roll = dice('forest');
  const wild = Array.from({ length: 44 }, () => ({ x: roll() * 1600, d: roll() })).sort((a, b) => a.d - b.d).map(({ x, d }) => { const h = 34 + d * 34, y = 545 + d * 62 + Math.sin(x / 210) * 10; return `<path d="M${x} ${y}l${h * .3} 0-${h * .3} -${h}-${h * .3} ${h}z" fill="${d < .5 ? '#1c8a58' : '#14714a'}"/>`; }).join('');
  sky.innerHTML = `<svg viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="s1" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0b5b58"/><stop offset=".38" stop-color="#35b98b"/><stop offset=".72" stop-color="#d6ff9c"/></linearGradient><linearGradient id="s2" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2aa568"/><stop offset="1" stop-color="#0b5a3a"/></linearGradient></defs><rect width="1600" height="900" fill="url(#s1)"/><circle class="sun" cx="1130" cy="390" r="74" fill="#fdffd9"/>
  <g class="far"><g transform="translate(0 96)"><path d="M0 470 130 330l60 50 130-190 95 130 70-55 130 160 105-90 95 75 150-215 120 165 80-70 125 145 110-95 90 75 110-60v400H0z" fill="#f2fff4" opacity=".92"/><path d="M320 190l95 130-40-15-32 38-30-58-46 34zM965 195l120 165-52-24-36 42-34-72-54 40z" fill="#9fdcc5" opacity=".6"/></g></g>
  <path class="mid" d="M0 560q200-110 430-50t430-20 380-10 360-30v500H0z" fill="#67d49a"/>${wild}<path d="M0 640q260-90 600-30t1000-40v400H0z" fill="url(#s2)"/><g fill="none" stroke="#7be495" stroke-opacity=".28" stroke-width="3"><path d="M0 700q300-70 640-20t960-40M0 755q340-60 720-10t880-30M0 815q360-46 760-4t840-22"/></g></svg>`;
  data.plots.forEach((plot, i) => {
    const row = Math.floor(i / 12), b = make(plot.planted ? 'button' : 'div', `plot${plot.planted ? '' : ' empty'}`), size = plot.planted ? Math.min(1, .5 + (Date.now() - new Date(plot.planted)) / 864e5 / 3650) : 0;
    b.style.cssText = `--x:${(5.2 + i % 12 * 8.15 + (row % 2) * 2.6).toFixed(1)}%;--y:${(5 + (2 - row) * 9 + Math.sin(i * 1.7) * 2).toFixed(1)}%;--z:${(.72 + row * .16).toFixed(2)};--n:${i}`;
    if (plot.planted) {
      b.type = 'button'; b.innerHTML = `<svg viewBox="-170 -330 340 335">${grow(plot.login, plot.kind, size)}</svg>`; b.append(make('span', 'tag', plot.login)); b.setAttribute('aria-label', `${plot.login}'s tree`);
      b.addEventListener('click', () => { const who = $('#who'); who.value = plot.login; who.dispatchEvent(new Event('input')); $('#forest').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); });
    } else { b.innerHTML = '<svg viewBox="-20 -44 40 48"><path d="M0 2V-20" stroke="#0a3a28" stroke-width="3"/><path d="M0-16c-1-10-7-14-15-14 0 9 6 14 15 14M0-20c1-10 7-15 15-15 0 9-6 15-15 15" fill="#c8ff5c" stroke="none"/><ellipse cy="2" rx="13" ry="3.500" fill="#0a3a28" stroke="none" opacity=".5"/></svg>'; b.append(make('span', 'tag', monthName(plot.month))); b.title = `Waiting for ${monthName(plot.month)}`; }
    plots.append(b);
  });
  if (!calm) addEventListener('scroll', () => { const r = sky.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) sky.style.setProperty('--p', (r.top / innerHeight).toFixed(3)); }, { passive: true });
}
