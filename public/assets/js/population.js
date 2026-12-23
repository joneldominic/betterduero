/* Better Duero - population by barangay on the statistics page.
   The page lists every barangay in plain HTML. This script adds the controls: switch the figure,
   sort the list, and a map shaded by the same figure. Pointing at a barangay on the list or the
   map marks it on both. Without the script, the plain list stays as it is. */

(function () {
  'use strict';

  const LEAFLET = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet';
  const HASH = {
    css: 'sha384-sHL9NAb7lN7rfvG5lfHpm643Xkcjzp4jFvuavGOndn6pjVqS6ny56CAt3nsEVT4H',
    js: 'sha384-cxOPjt7s7Iz04uaHJceBmS+qpjv2JkIHNVcuOrM+YHwZOmJGBXI00mdUXEq65HTH',
  };
  // Light to dark blue, and grey for a fall in population
  const SHADES = ['#dbe4f7', '#a9bfec', '#6f93db', '#3563c4', '#0032a0'];
  const DOWN = '#9ca3af';
  const MARK = { color: '#9a3412', weight: 3, fillColor: '#f97316', fillOpacity: 0.75 };

  function add(tag, props) {
    return new Promise((done, fail) => {
      const el = Object.assign(document.createElement(tag), { crossOrigin: 'anonymous' }, props);
      el.onload = done;
      el.onerror = () => fail(new Error('Leaflet did not load'));
      document.head.append(el);
    });
  }

  const number = (n) => n.toLocaleString('en-US');

  const MEASURES = {
    pop: { value: (r) => r.p24, text: (v) => number(v) },
    change: {
      value: (r) => (r.p24 / r.p20 - 1) * 100,
      text: (v) => `${v >= 0 ? '+' : '\u2212'}${Math.abs(v).toFixed(1)}%`,
    },
    density: { value: (r) => r.p24 / r.area, text: (v) => number(Math.round(v)) },
  };

  document.addEventListener('DOMContentLoaded', () => {
    const list = document.querySelector('.distribution-list');
    const controls = document.querySelector('.dist-controls');
    if (!list || !controls) return;

    const rows = [...list.querySelectorAll('.barangay-row')].map((el) => ({
      el,
      psgc: el.dataset.psgc,
      name: el.querySelector('.name').textContent.trim(),
      p24: Number(el.dataset.p24),
      p20: Number(el.dataset.p20),
      area: Number(el.dataset.area),
      bar: el.querySelector('.bar'),
      figure: el.querySelector('.pop'),
      rank: el.querySelector('.rank'),
    }));
    const byPsgc = new Map(rows.map((r) => [r.psgc, r]));
    const state = { measure: 'pop', sort: 'big', shapes: null, current: null };

    controls.hidden = false;

    function shade(r) {
      const m = MEASURES[state.measure];
      const v = m.value(r);
      if (state.measure === 'change' && v < 0) return DOWN;
      const values = rows.map((x) => m.value(x)).filter((x) => state.measure !== 'change' || x >= 0);
      const lo = Math.min(...values);
      const hi = Math.max(...values);
      const step = hi === lo ? 0 : Math.min(SHADES.length - 1, Math.floor(((v - lo) / (hi - lo)) * SHADES.length));
      return SHADES[step];
    }

    function render() {
      const m = MEASURES[state.measure];
      const top = Math.max(...rows.map((r) => Math.abs(m.value(r))));
      rows.forEach((r) => {
        const v = m.value(r);
        r.figure.textContent = m.text(v);
        r.bar.style.width = `${((Math.abs(v) / top) * 100).toFixed(1)}%`;
        r.bar.classList.toggle('bar--down', v < 0);
      });
      const order = [...rows].sort((a, b) =>
        state.sort === 'az' ? a.name.localeCompare(b.name) : (m.value(b) - m.value(a)) * (state.sort === 'small' ? -1 : 1)
      );
      // The rank is always by the figure, largest first, whatever the order of the list
      const ranked = [...rows].sort((a, b) => m.value(b) - m.value(a));
      ranked.forEach((r, i) => {
        r.rank.textContent = `#${i + 1}`;
      });
      order.forEach((r) => list.append(r.el));
      document.querySelectorAll('.dist-note').forEach((note) => {
        note.hidden = note.dataset.measure !== state.measure;
      });
      if (state.shapes) state.shapes.eachLayer((shape) => paint(shape));
    }

    function paint(shape) {
      const r = byPsgc.get(shape.feature.properties.psgc);
      if (!r) return;
      shape.setStyle(
        r === state.current ? MARK : { color: '#ffffff', weight: 1.5, fillColor: shade(r), fillOpacity: 0.9 }
      );
      if (r === state.current) shape.bringToFront();
    }

    function mark(r) {
      if (state.current === r) return;
      if (state.current) state.current.el.classList.remove('is-current');
      state.current = r;
      if (r) r.el.classList.add('is-current');
      if (state.shapes) state.shapes.eachLayer((shape) => paint(shape));
    }

    controls.addEventListener('change', (event) => {
      if (event.target.name === 'dist-measure') state.measure = event.target.value;
      if (event.target.name === 'dist-sort') state.sort = event.target.value;
      render();
    });
    rows.forEach((r) => {
      r.el.addEventListener('mouseenter', () => mark(r));
      r.el.addEventListener('focusin', () => mark(r));
    });
    list.addEventListener('mouseleave', () => mark(null));

    render();

    const box = document.getElementById('dist-map');
    if (!box) return;
    box.hidden = false;
    const start = () => draw(box).catch((error) => {
      console.warn('Population map not available:', error.message);
      box.setAttribute('data-map-loaded', 'unavailable');
    });
    if (!('IntersectionObserver' in window)) return start();
    const near = new IntersectionObserver(
      (entries) => {
        if (!entries.some((entry) => entry.isIntersecting)) return;
        near.disconnect();
        start();
      },
      { rootMargin: '300px' }
    );
    near.observe(box);

    async function draw(el) {
      const base = document.documentElement.getAttribute('data-base') || '';
      const [response] = await Promise.all([
        fetch(`${base}data/barangay-boundaries.geojson`),
        add('link', { rel: 'stylesheet', href: `${LEAFLET}.css`, integrity: HASH.css }),
        add('script', { src: `${LEAFLET}.js`, integrity: HASH.js }),
      ]);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const geo = await response.json();

      el.textContent = '';
      const map = L.map(el, { scrollWheelZoom: false, zoomSnap: 0.25 });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        opacity: 0.5,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> | NAMRIA, PSA',
      }).addTo(map);
      state.shapes = L.geoJSON(geo, {
        onEachFeature(feature, shape) {
          const r = byPsgc.get(feature.properties.psgc);
          if (!r) return;
          shape.bindTooltip(() => `${r.name}: ${MEASURES[state.measure].text(MEASURES[state.measure].value(r))}`, {
            sticky: true,
          });
          shape.on({
            mouseover: () => mark(r),
            mouseout: () => mark(null),
            click: () => {
              window.location.href = r.el.querySelector('a').href;
            },
          });
        },
      }).addTo(map);
      state.shapes.eachLayer((shape) => paint(shape));
      map.fitBounds(state.shapes.getBounds(), { padding: [8, 8] });
      el.setAttribute('data-map-loaded', 'true');
    }
  });
})();
