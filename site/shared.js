const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const make = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const icon = name => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', `#i-${name}`); s.append(u); return s; };

// Slow green light behind the editor. Drawn small, only while it is on screen.
{
  const canvas = $('.aurora'), gl = !calm && canvas.getContext('webgl', { antialias: false, powerPreference: 'low-power' });
  if (gl) {
    const shader = (type, text) => { const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); return s; };
    const program = gl.createProgram();
    gl.attachShader(program, shader(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
    gl.attachShader(program, shader(gl.FRAGMENT_SHADER, `precision mediump float;uniform vec2 r,m;uniform float t;
      float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float f(vec2 p){return .55*n(p)+.28*n(p*2.1+3.)+.17*n(p*4.3+7.);}
      void main(){vec2 u=gl_FragCoord.xy/r,p=vec2(u.x*r.x/r.y,u.y);
        float a=f(p*1.3+vec2(t*.05,-t*.03)),b=f(p*1.7+a*1.6+vec2(-t*.04,t*.05)+m*.25);
        float band=smoothstep(.35,.8,b)*smoothstep(.1,.95,u.y);
        vec3 c=mix(vec3(.02,.08,.05),vec3(.05,.52,.32),band);
        c=mix(c,vec3(.10,.62,.56),smoothstep(.5,.8,a)*band*.8);
        c+=vec3(.42,.62,.12)*pow(band,3.)*smoothstep(.45,.75,f(p*2.+t*.06))*.75;
        c*=mix(1.,.5,smoothstep(.55,0.,u.x)*smoothstep(.3,.9,u.y));
        gl_FragColor=vec4(c+(h(gl_FragCoord.xy+t)-.5)*.02,1.);}`));
    gl.linkProgram(program);
    if (gl.getProgramParameter(program, gl.LINK_STATUS)) {
      gl.useProgram(program);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0); gl.bindAttribLocation(program, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
      const [r, m, t] = ['r', 'm', 't'].map(k => gl.getUniformLocation(program, k));
      const aim = { x: 0, y: 0 }, now = { x: 0, y: 0 };
      let seen = true, last = 0;
      const size = () => { canvas.width = canvas.clientWidth / 2.5; canvas.height = canvas.clientHeight / 2.5; gl.viewport(0, 0, canvas.width, canvas.height); };
      const frame = time => {
        if (seen && !document.hidden && time - last > 33) {
          last = time; now.x += (aim.x - now.x) * .04; now.y += (aim.y - now.y) * .04;
          gl.uniform2f(r, canvas.width, canvas.height); gl.uniform2f(m, now.x, now.y); gl.uniform1f(t, time / 1000);
          gl.drawArrays(gl.TRIANGLES, 0, 3);
        }
        requestAnimationFrame(frame);
      };
      size(); addEventListener('resize', size);
      addEventListener('pointermove', e => { aim.x = e.clientX / innerWidth; aim.y = -e.clientY / innerHeight; }, { passive: true });
      new IntersectionObserver(([e]) => { seen = e.isIntersecting; }).observe(canvas);
      requestAnimationFrame(frame); canvas.classList.add('on');
    }
  }
}

{ const s = $('.sign'); s.replaceChildren(...[...s.textContent].map(l => make('span', '', l))); }

// Parts of a section arrive in reading order, once.
if (!calm && 'IntersectionObserver' in window) {
  const parts = $$('.wide > *, .demo > *, .crew > h2, .crew > .lead, .crew > .acts, .score h3, .score p, .leap, .note p, .choose button, .does, .browser, .join form, .offers li, .places li, .rank, .prizes li, .grow > *, .terms li');
  const seen = new IntersectionObserver(entries => {
    entries.filter(e => e.isIntersecting).forEach((e, n) => {
      const el = e.target;
      el.style.setProperty('--n', Math.min(n, 9)); el.classList.add('go'); void el.offsetWidth; el.classList.remove('wait');
      seen.unobserve(el); setTimeout(() => el.classList.remove('go'), 2600);
    });
  }, { rootMargin: '0px 0px -6% 0px' });
  for (const p of parts) if (p.getBoundingClientRect().top > innerHeight) { p.classList.add('wait'); seen.observe(p); }
}
