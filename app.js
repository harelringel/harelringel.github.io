// Renders resume.json into the page, then runs Nemala's monitor and the ant trail.
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const list = (items, fn) => (items || []).map(fn).join('');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
// art size in pixels, and how much each planet is enlarged
const PLANETS = { golana: [92, 92, 3], nemala: [84, 84, 3], agent: [124, 64, 3], foyer: [72, 72, 3] };

const link = (href, text) => `<a href="${esc(href)}" target="_blank" rel="noopener">${esc(text)}</a>`;

function about(d) {
  return `<div class="about">
    <img src="${esc(d.photo)}" width="720" height="720" alt="${esc(d.name)}, smiling, in front of a starry sky">
    <div><h2>About</h2>${list(d.profile, p => `<p class="text">${esc(p)}</p>`)}
      <dl class="skills">${list(Object.entries(d.skills), ([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`)}</dl></div>
  </div>`;
}

function world(p) {
  const [w, h, k] = PLANETS[p.id];
  return `<article class="world">
    <img class="planet" src="assets/planet-${esc(p.id)}.png" width="${w * k}" height="${h * k}" alt="">
    <div class="copy"><h3>${link(p.link, p.name)}</h3>
      <p class="status">${esc(p.status)}</p>
      <p>${esc(p.description)}</p>
      <p class="links">${link(p.link, p.action)}</p></div>
  </article>`;
}

const experience = d => `<h2>Experience</h2>
  <div class="jobs">${list(d.experience, j => `<article class="job"><p class="years">${esc(j.period)}</p>
    <div><h3>${esc(j.title)}</h3><p class="org">${esc(j.company)}</p><ul>${list(j.achievements, a => `<li>${esc(a)}</li>`)}</ul></div></article>`)}</div>
  <div class="pair">
    <div><h3>Education</h3><ul>${list(d.education, e => `<li><b>${esc(e.degree)}</b><span>${esc(e.institution)}, ${esc(e.period)}</span></li>`)}</ul></div>
    <div><h3>Volunteering</h3><ul>${list(d.social, s => `<li><b>${esc(s.role)}</b><span>${esc([s.organization, s.period].filter(Boolean).join(', '))}</span></li>`)}</ul></div>
  </div>`;

const contact = d => `<h2>Say hello</h2>
  <p>Tell me about a product you tried, or a task that repeats too often.</p>
  <a class="mail" href="mailto:${esc(d.contact.email)}">${esc(d.contact.email)}</a>
  <div class="out">${link(d.contact.linkedin, 'LinkedIn')}${link(d.contact.github, 'GitHub')}${link(d.contact.nemala, 'Nemala')}</div>
  <small>© ${new Date().getFullYear()} ${esc(d.name)}</small>`;

// The CRT shows one product at a time; clicking it changes the channel.
function monitor(ps) {
  const screen = $('screen'), now = $('now');
  let n = 0, timer;
  const show = i => {
    n = i % ps.length;
    screen.style.setProperty('--n', n);
    screen.classList.remove('flip'); void screen.offsetWidth; screen.classList.add('flip');
    now.textContent = ps[n].name; now.href = ps[n].link;
  };
  const run = () => { clearInterval(timer); if (!calm.matches) timer = setInterval(() => document.hidden || show(n + 1), 4500); };
  $('channel').addEventListener('click', () => { show(n + 1); run(); });
  now.addEventListener('focus', () => clearInterval(timer));
  now.addEventListener('blur', run);
  now.addEventListener('pointerenter', () => clearInterval(timer));
  now.addEventListener('pointerleave', run);
  run();
}

// Lofi for the desk: silent, and not downloaded, until someone asks for it. PAD and LOOP match tools/music/build.py.
function music() {
  const b = $('music'), PAD = .25, LOOP = 51.2;
  let ctx, gain, ready, on = false;
  const load = async () => {
    const r = await fetch('assets/lofi.mp3?v=1');
    if (!r.ok) throw new Error(r.status);
    const s = ctx.createBufferSource();
    s.buffer = await ctx.decodeAudioData(await r.arrayBuffer());
    s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + LOOP;
    s.connect(gain); s.start(0, PAD);
  };
  b.addEventListener('click', async () => {
    on = !on;
    b.setAttribute('aria-pressed', on); b.textContent = on ? 'Pause music' : 'Play music';
    try {
      if (!ctx) { ctx = new AudioContext(); gain = ctx.createGain(); gain.gain.value = 0; gain.connect(ctx.destination); }
      if (on) { await ctx.resume(); await (ready ??= load()); }
      gain.gain.setTargetAtTime(on ? .45 : 0, ctx.currentTime, on ? .5 : .12);
      if (!on) setTimeout(() => on || ctx.suspend(), 700);
    } catch (e) {
      console.error('Could not play the music', e);
      ready = null; on = false; b.setAttribute('aria-pressed', false); b.textContent = 'Music did not load. Try again';
    }
  });
}

// A dotted trail joins the planets, and an ant walks it as you scroll.
function trail() {
  const box = $('system');
  box.insertAdjacentHTML('afterbegin', '<svg class="trail" aria-hidden="true"><path/></svg><img class="ant" src="assets/ant.png" alt="">');
  const path = box.querySelector('path'), ant = box.querySelector('.ant');
  let total = 0, queued = false;
  const walk = () => {
    queued = false;
    if (!total) return;
    const r = box.getBoundingClientRect();
    const at = total * Math.min(1, Math.max(0, (innerHeight * .6 - r.top) / r.height));
    const a = path.getPointAtLength(at), b = path.getPointAtLength(Math.min(total, at + 4)), c = path.getPointAtLength(Math.max(0, at - 4));
    ant.style.transform = `translate(${a.x}px,${a.y}px) rotate(${Math.atan2(b.y - c.y, b.x - c.x)}rad)`;
  };
  const lay = () => {
    const o = box.getBoundingClientRect();
    const pts = [...box.querySelectorAll('.planet')].map(e => { const r = e.getBoundingClientRect(); return [r.left - o.left + r.width / 2, r.top - o.top + r.height / 2]; });
    let d = `M${pts[0]}`;
    for (let i = 1; i < pts.length; i++) {
      const [x, y] = pts[i - 1], [u, v] = pts[i], m = (y + v) / 2;
      d += ` C${x},${m} ${u},${m} ${u},${v}`;
    }
    path.setAttribute('d', d); total = path.getTotalLength(); walk();
  };
  const seen = new ResizeObserver(lay); seen.observe(box);
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(walk); } }, { passive: true });
}

music();
fetch('resume.json?v=4').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
  $('about-body').innerHTML = about(d);
  $('system').innerHTML = list(d.products, world);
  $('experience-body').innerHTML = experience(d);
  $('contact-body').innerHTML = contact(d);
  monitor(d.products);
  trail();
  if (location.hash.length > 1) $(location.hash.slice(1))?.scrollIntoView();
}).catch(e => {
  console.error('Could not load resume.json', e);
  $('about-body').innerHTML = '<p>The resume did not load. Please refresh, or find me on <a href="https://www.linkedin.com/in/harel-ringel">LinkedIn</a>.</p>';
});
