// Syntax colours for many languages at once: comments, strings, numbers, keywords, calls, types.
const WORDS = new Set('abstract as assert async await begin bool break byte case catch char class const continue data def default defer del delete dim do done double elif else elsif end enum esac except export extends extern false fi final finally float fn for foreach from func function global goto go if impl implements import in include inline int interface is lambda let local long loop match mod module mut namespace new nil none not null object of or and package pass print println private procedure program protected pub public raise require return select self short signed sizeof static string struct sub super switch template then this throw throws to trait true try type typedef typename typeof union unless unsigned until use using val var virtual void where while with yield'.split(' '));
const HASH = new Set('py rb sh r R pl yml yaml toml ex cr nim'.split(' '));
function paint(line, ext, state) {
  const out = document.createDocumentFragment();
  const add = (text, cls) => out.append(cls ? make('span', cls, text) : text);
  const lone = HASH.has(ext) ? '#.*' : ext === 'sql' || ext === 'hs' ? '--.*' : '\\/\\/.*';
  const rule = new RegExp(`(${lone}|\\/\\*.*?(?:\\*\\/|$)|<!--.*?(?:-->|$))|("(?:\\\\.|[^"\\\\])*"?|'(?:\\\\.|[^'\\\\])*'|\`[^\`]*\`)|(\\b\\d[\\w.]*)|([A-Za-z_][\\w]*)(\\s*\\()?`, 'g');
  if (state.open) {
    const end = line.indexOf('*/');
    if (end < 0) { add(line, 'c'); return out; }
    add(line.slice(0, end + 2), 'c'); line = line.slice(end + 2); state.open = false;
  }
  let at = 0;
  for (const m of line.matchAll(rule)) {
    add(line.slice(at, m.index)); at = m.index + m[0].length;
    if (m[1]) { add(m[0], 'c'); state.open = m[1].startsWith('/*') && !m[1].endsWith('*/'); }
    else if (m[2]) add(m[0], 's');
    else if (m[3]) add(m[0], 'n');
    else {
      add(m[4], WORDS.has(m[4].toLowerCase()) ? 'k' : m[5] ? 'f' : /^[A-Z][a-z]/.test(m[4]) ? 't' : '');
      if (m[5]) add(m[5]);
    }
  }
  add(line.slice(at));
  return out;
}
const colour = (box, ext) => { const state = {}; box.replaceChildren(...box.textContent.split('\n').flatMap((l, i) => [i ? '\n' : '', paint(l, ext, state)])); };

// The editor: everyone's own program, opened by the person who wrote it.
const NAMES = { py: 'Python', cpp: 'C++', c: 'C', java: 'Java', js: 'JavaScript', jsx: 'React', ts: 'TypeScript', html: 'HTML', sql: 'SQL', mal: 'Malbolge', hs: 'Haskell', cs: 'C#', f90: 'Fortran', rs: 'Rust', vb: 'Visual Basic', r: 'R', groovy: 'Groovy', fs: 'F#', zig: 'Zig', cobol: 'COBOL', clj: 'Clojure', m: 'MATLAB', gradle: 'Gradle', chef: 'Chef', bf: 'Brainfuck', sh: 'Bash', vala: 'Vala', golang: 'Go', go: 'Go', bhai: 'Bhailang', pl: 'Perl', rexx: 'Rexx', bas: 'BASIC', qbasic: 'QBasic', kt: 'Kotlin', p8: 'PICO-8', b: 'B', swift: 'Swift' };
const TINTS = ['#3df08a', '#c8ff5c', '#45e6cf', '#ffcb5e', '#ff8674', '#7cc4ff', '#f3a6ff'];
{
  const people = JSON.parse($('#programs').textContent);
  const faces = $$('.faces li'), tree = $('.tree'), tabs = $('.files'), code = $('#code'), page = $('.page pre'), map = $('.map'), hold = $('#hold');
  const files = people.map((p, i) => {
    const ext = p.file.includes('.') ? p.file.split('.').pop() : '';
    return { ...p, i, ext, tint: TINTS[i % TINTS.length], lang: NAMES[ext.toLowerCase()] || 'Plain text' };
  });
  const chip = f => { const e = make('i', 'kind', (f.ext || 'txt').slice(0, 3).toLowerCase()); e.style.fontStyle = 'normal'; e.style.setProperty('--k', TINTS[(f.ext.charCodeAt(0) || 0) % TINTS.length]); return e; };
  const row = f => { const b = make('button'); b.type = 'button'; b.append(chip(f), make('span', '', f.file)); b.title = `${f.file}, by ${f.login}`; return b; };
  const readable = files.filter(f => f.code && f.code.split('\n').length > 2);
  let current, opened = [], typing, paused = calm, busy = false, turn = Math.floor(Math.random() * readable.length);

  const draw = lines => {
    const ratio = Math.min(devicePixelRatio, 2), w = map.clientWidth, h = map.clientHeight, pen = map.getContext('2d');
    if (!w) return;
    map.width = w * ratio; map.height = h * ratio; pen.scale(ratio, ratio);
    lines.slice(0, Math.floor(h / 3)).forEach((l, y) => { const pad = l.length - l.trimStart().length; pen.fillStyle = `rgb(120 255 186 / ${l.trim() ? .45 : 0})`; pen.fillRect(6 + pad * .7, 8 + y * 3, Math.min(l.trim().length * .7, w - 12 - pad * .7), 1.6); });
  };
  const open = (f, still) => {
    if (f === current) return;
    clearInterval(typing);
    faces[current?.i]?.classList.remove('on');
    current = f;
    faces[f.i].classList.add('on');
    const lines = (f.code || 'Thank you for being here.').split('\n'), state = {};
    const caret = make('i', 'caret'); caret.dataset.who = f.login; caret.style.setProperty('--c', f.tint);
    const rows = lines.map((l, n) => { const e = make('span', 'ln'); e.dataset.n = n + 1; e.append(paint(l, f.ext.toLowerCase(), state)); return e; });
    code.replaceChildren(...rows); page.scrollTo(0, 0); draw(lines);
    $('#lang').textContent = f.lang; $('#lines').textContent = `${lines.length} line${lines.length > 1 ? 's' : ''}`;
    let at = 0;
    const place = n => { rows[at].classList.remove('at'); at = n; rows[at].classList.add('at'); rows[at].append(caret); };
    const last = Math.min(rows.length, 17) - 1;
    if (calm || still) place(last);
    else {
      rows.slice(0, last + 1).forEach(r => { r.style.visibility = 'hidden'; });
      let n = 0;
      const step = () => { rows[n].style.visibility = ''; place(n); if (n++ >= last) clearInterval(typing); };
      step(); if (last) typing = setInterval(step, 60);
    }
    if (f.file) {
      const known = opened.find(o => o.f === f);
      if (!known) {
        const tab = row(f); tab.tabIndex = -1; tab.classList.add('new'); tab.addEventListener('click', () => { busy = true; open(f); });
        opened.push({ f, tab }); tabs.append(tab);
        if (opened.length > 4) opened.shift().tab.remove();
      }
      opened.forEach(o => o.tab.classList.toggle('on', o.f === f));
    }
    $$('button', tree).forEach(b => b.setAttribute('aria-current', b.f === f));
    const mine = $$('button', tree).find(b => b.f === f);
    if (mine) tree.scrollTo({ top: mine.offsetTop - tree.offsetTop - tree.clientHeight / 2, behavior: calm ? 'auto' : 'smooth' });
  };
  files.filter(f => f.file).sort((a, b) => a.file.localeCompare(b.file)).forEach(f => { const b = row(f); b.f = f; b.addEventListener('click', () => { busy = true; open(f); }); tree.append(b); });
  // Faces swell under the pointer like a dock, and show what that person wrote.
  const field = $('.faces'), peek = $('.peek'), hush = () => { peek.classList.remove('on'); faces.forEach(l => l.style.removeProperty('--s')); };
  const show = i => {
    const f = files[i], box = faces[i].getBoundingClientRect(), home = field.parentElement.getBoundingClientRect();
    peek.style.setProperty('--c', f.tint);
    $('b', peek).textContent = f.login; $('span', peek).textContent = f.file ? ` ${f.verb} ${f.file}` : ' is a contributor';
    const lines = (f.code || 'Thank you for being here.').split('\n').slice(0, 9), state = {};
    $('code', peek).replaceChildren(...lines.flatMap((l, n) => [n ? '\n' : '', paint(l, f.ext.toLowerCase(), state)]));
    const wide = peek.offsetWidth, x = Math.max(12, Math.min(box.left + box.width / 2 - wide / 2, innerWidth - wide - 12)), above = box.top > peek.offsetHeight + 90;
    peek.style.left = `${x - home.left}px`; peek.style.top = `${(above ? box.top - peek.offsetHeight - 26 : box.bottom + 26) - home.top}px`;
    peek.classList.add('on');
  };
  faces.forEach((face, i) => {
    face.style.setProperty('--i', i); face.style.setProperty('--c', files[i].tint);
    face.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') show(i); });
    face.addEventListener('focusin', () => show(i)); face.addEventListener('focusout', hush);
  });
  if (!calm) field.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    const unit = faces[0].offsetWidth;
    faces.forEach(l => { const x = l.offsetLeft + unit / 2 + field.getBoundingClientRect().left - field.offsetLeft, y = l.offsetTop + unit / 2 + field.getBoundingClientRect().top - field.offsetTop; const far = Math.hypot(e.clientX - x, e.clientY - y) / unit; l.style.setProperty('--s', far < 2.6 ? 1 + .42 * Math.cos(far / 2.6 * Math.PI / 2) : 1); });
  }, { passive: true });
  field.addEventListener('pointerleave', hush);
  new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { field.classList.add('seen'); o.disconnect(); } }).observe(field);
  $('.ide').addEventListener('pointerleave', () => { busy = false; });
  const next = () => { turn = (turn + 23) % readable.length; open(readable[turn]); };
  const label = () => { $('span', hold).textContent = paused ? 'Play' : 'Pause'; $('use', hold).setAttribute('href', paused ? '#i-play' : '#i-pause'); };
  hold.addEventListener('click', () => { paused = !paused; busy = false; label(); if (!paused) next(); });
  label(); next();
  setInterval(() => { if (!paused && !busy && !document.hidden && scrollY < innerHeight * .8) next(); }, 5200);
  addEventListener('resize', () => draw((current.code || '').split('\n')));

  // The terminal plays back real, recorded output.
  const terms = JSON.parse($('#terms').textContent), term = $('#term'), buttons = $$('[data-term]');
  let feed;
  const run = (name, still) => {
    clearInterval(feed);
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.term === name));
    const lines = terms[name].split('\n').map(l => make('span', l.startsWith('$') ? '' : /passed|agree|ready|kept/.test(l) ? 'good' : /^error|panicked/.test(l) ? 'oops' : '', l + '\n'));
    lines.filter(l => l.textContent.startsWith('$')).forEach(l => l.replaceChildren(make('b', '', l.textContent)));
    term.replaceChildren();
    if (calm || still) return term.append(...lines);
    const step = () => { const l = lines.shift(); if (!l) return clearInterval(feed); term.append(l); term.parentElement.scrollTop = 1e5; };
    step(); feed = setInterval(step, 170);
  };
  buttons.forEach(b => b.addEventListener('click', () => run(b.dataset.term)));
  setTimeout(() => run('vote'), calm ? 0 : 1200);
}

// The stage follows the step being read.
{
  const stage = $('.stage'), beats = $$('.beats li'), say = $('.tally span');
  const set = i => { stage.dataset.step = i; beats.forEach((b, n) => b.classList.toggle('on', n === i)); say.textContent = beats[i].dataset.say; };
  $$('.try pre code').forEach(c => colour(c, 'py'));
  set(calm ? beats.length - 1 : 0);
  if (!calm) {
    const watch = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) set(beats.indexOf(e.target)); }), { rootMargin: innerWidth > 900 ? '-48% 0px -48% 0px' : '-70% 0px -28% 0px' });
    beats.forEach(b => watch.observe(b));
  }
}

// Tabs: ways to install, and one benchmark at a time.
for (const list of $$('[role=tablist]')) {
  const tabs = $$('[role=tab]').filter(t => list.contains(t)), panel = tab => document.getElementById(tab.getAttribute('aria-controls')), race = !!list.closest('.bench');
  const pick = (tab, focus) => { for (const t of tabs) { const on = t === tab; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; panel(t).hidden = !on; } if (focus) tab.focus(); };
  if (race) pick(tabs[0]);
  const show = (tab, focus) => {
    pick(tab, focus);
    if (calm || !race) return;
    const bars = [...panel(tab).querySelectorAll('.leap')];
    for (const b of bars) { b.classList.remove('go'); b.classList.add('wait'); }
    void list.offsetWidth;
    for (const b of bars) { b.classList.add('go'); void b.offsetWidth; b.classList.remove('wait'); }
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => show(tab));
    tab.addEventListener('keydown', e => { const by = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (by) { e.preventDefault(); show(tabs[(i + by + tabs.length) % tabs.length], true); } });
  });
}
for (const box of $$('.cmd')) {
  const button = make('button', 'copy'), text = make('span', '', 'Copy'); button.type = 'button'; button.append(icon('copy'), text);
  button.addEventListener('click', async () => {
    let ok = true;
    try { await navigator.clipboard.writeText($('code', box).textContent); } catch { ok = false; getSelection().selectAllChildren($('code', box)); }
    text.textContent = ok ? 'Copied' : 'Selected'; button.classList.toggle('did', ok); $('use', button).setAttribute('href', ok ? '#i-check' : '#i-copy');
    setTimeout(() => { text.textContent = 'Copy'; button.classList.remove('did'); $('use', button).setAttribute('href', '#i-copy'); }, 1700);
  });
  box.append(button);
}

// Card browser: search every card, or one topic.
{
  const q = $('#q'), cards = $$('.list details'), topics = $$('.topics button'), count = $('.count'), list = $('.list');
  const none = make('p', 'none'); none.append('No card covers that yet. ', Object.assign(make('a', '', 'Propose one'), { href: '#join' }), ' and it can be in the next version.');
  const text = cards.map(c => c.dataset.find);
  let topic = '';
  const show = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    cards.forEach((c, i) => {
      const yes = words.every(w => text[i].includes(w)) && (words.length || !topic || c.dataset.topic === topic);
      c.hidden = !yes; if (!yes) c.open = false; n += yes;
      const t = $('.t1', c), name = t.textContent, at = words.length ? name.toLowerCase().indexOf(words[0]) : -1;
      t.replaceChildren(...(at < 0 ? [name] : [name.slice(0, at), make('mark', '', name.slice(at, at + words[0].length)), name.slice(at + words[0].length)]));
    });
    topics.forEach(b => b.setAttribute('aria-pressed', !words.length && b.dataset.topic === topic));
    count.textContent = `${n} card${n === 1 ? '' : 's'}`;
    none.remove(); if (!n) list.append(none);
    list.scrollTop = 0;
  };
  topics.forEach(b => b.addEventListener('click', () => { topic = b.dataset.topic; q.value = ''; show(); }));
  q.addEventListener('input', show);
  q.addEventListener('keydown', e => { if (e.key === 'Escape') { q.value = ''; show(); } if (e.key === 'ArrowDown' || e.key === 'Enter') { e.preventDefault(); $('summary', cards.find(c => !c.hidden))?.focus(); } });
  list.addEventListener('toggle', e => { const c = e.target; if (c.open && !c.done) { c.done = true; $$('pre[data-lang] code', c).forEach(x => colour(x, x.parentElement.dataset.lang)); } }, true);
  const find = () => { $('#cards').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); q.focus({ preventScroll: true }); };
  $$('[data-find]').forEach(b => b.addEventListener('click', find));
  addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); find(); } });
  if (!/Mac|iPhone|iPad/.test(navigator.platform)) $$('kbd').forEach(k => { k.textContent = 'Ctrl K'; });
  topic = topics[0].dataset.topic; show();
}

$('.join form').addEventListener('submit', e => { e.target.elements.title.value = `Card: ${e.target.elements.topic.value}`; });

$$('.open button').forEach(b => b.addEventListener('click', () => { const box = $('#topic'); box.value = b.textContent; box.focus(); }));

// Small touches: light under the pointer, a button that leans in, letters that hop.
$$('.offers a, .does').forEach(e => e.addEventListener('pointermove', p => { const r = e.getBoundingClientRect(); e.style.setProperty('--mx', `${p.clientX - r.left}px`); e.style.setProperty('--my', `${p.clientY - r.top}px`); }));
if (!calm && matchMedia('(hover: hover)').matches) {
  const b = $('.pitch .button');
  b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .14}px, ${(e.clientY - r.top - r.height / 2) * .25}px)`; });
  b.addEventListener('pointerleave', () => { b.style.transform = ''; });
}

