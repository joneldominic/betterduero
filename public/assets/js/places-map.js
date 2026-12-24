/* Better Duero - the map explorer on map/.
   The page lists every place in plain HTML, grouped. This script adds a search box and group
   switches that filter the list and the pins together, a "Show on map" button on each place, and
   the map itself. Without it, the plain list stays as it is. */

(function () {
  'use strict';

  const LEAFLET = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet';
  const HASH = {
    css: 'sha384-sHL9NAb7lN7rfvG5lfHpm643Xkcjzp4jFvuavGOndn6pjVqS6ny56CAt3nsEVT4H',
    js: 'sha384-cxOPjt7s7Iz04uaHJceBmS+qpjv2JkIHNVcuOrM+YHwZOmJGBXI00mdUXEq65HTH',
  };

  function add(tag, props) {
    return new Promise((done, fail) => {
      const el = Object.assign(document.createElement(tag), { crossOrigin: 'anonymous' }, props);
      el.onload = done;
      el.onerror = () => fail(new Error('Leaflet did not load'));
      document.head.append(el);
    });
  }

  // Lower case without accents, so "pinas" finds "Piñas"
  const plain = (text) => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

  document.addEventListener('DOMContentLoaded', () => {
    const tools = document.querySelector('.explorer-tools');
    const list = document.querySelector('.explorer-list');
    const box = document.getElementById('places-map');
    if (!tools || !list || !box) return;

    const groups = [...list.querySelectorAll('.place-group')];
    const places = groups.flatMap((group) =>
      [...group.querySelectorAll('.place-item')].map((el) => ({
        el,
        group,
        cat: group.dataset.cat,
        color: group.dataset.color,
        icon: group.dataset.icon,
        lat: Number(el.dataset.lat),
        lng: Number(el.dataset.lng),
        text: plain(el.textContent),
        pin: null,
      }))
    );
    const search = tools.querySelector('input[type="search"]');
    const count = tools.querySelector('.explorer-n');
    const one = tools.querySelector('.explorer-one');
    const many = tools.querySelector('.explorer-many');
    const empty = list.querySelector('.explorer-empty');
    let map = null;
    let pins = null;
    let town = null;
    let current = null;

    tools.hidden = false;
    box.hidden = false;
    empty.hidden = true;

    function filter() {
      const words = plain(search.value).split(/\s+/).filter(Boolean);
      const on = new Set([...tools.querySelectorAll('input[name="mp-cat"]:checked')].map((x) => x.value));
      let shown = 0;
      places.forEach((p) => {
        const show = on.has(p.cat) && words.every((w) => p.text.includes(w));
        p.el.hidden = !show;
        if (show) shown += 1;
        if (p.pin && pins) {
          if (show) pins.addLayer(p.pin);
          else pins.removeLayer(p.pin);
        }
      });
      groups.forEach((group) => {
        group.hidden = !group.querySelector('.place-item:not([hidden])');
      });
      count.textContent = shown;
      // "1 place shown", not "1 places shown"
      one.hidden = shown !== 1;
      many.hidden = shown === 1;
      empty.hidden = shown > 0;
    }

    function select(p, fly) {
      if (current) current.el.classList.remove('is-current');
      current = p;
      p.el.classList.add('is-current');
      if (!map || !p.pin) return;
      if (fly) {
        map.setView([p.lat, p.lng], Math.max(map.getZoom(), 16));
        // On a phone the map is above the list, so bring it into view
        if (window.innerWidth < 1024) box.scrollIntoView({ block: 'start' });
      }
      p.pin.openPopup();
    }

    tools.addEventListener('input', filter);
    tools.addEventListener('change', filter);
    tools.querySelector('.explorer-all').addEventListener('click', () => {
      search.value = '';
      tools.querySelectorAll('input[name="mp-cat"]').forEach((x) => {
        x.checked = true;
      });
      filter();
      if (map && town) map.fitBounds(town.getBounds(), { padding: [12, 12] });
    });
    places.forEach((p) => {
      const button = p.el.querySelector('.place-show');
      button.hidden = false;
      button.addEventListener('click', () => select(p, true));
    });

    filter();

    const start = () =>
      draw().catch((error) => {
        console.warn('Places map not available:', error.message);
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

    async function draw() {
      const base = document.documentElement.getAttribute('data-base') || '';
      const [response] = await Promise.all([
        fetch(`${base}data/barangay-boundaries.geojson`),
        add('link', { rel: 'stylesheet', href: `${LEAFLET}.css`, integrity: HASH.css }),
        add('script', { src: `${LEAFLET}.js`, integrity: HASH.js }),
      ]);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const shapes = await response.json();

      box.textContent = '';
      const edge = shapes.outline.map(([lng, lat]) => [lat, lng]);
      map = L.map(box, { scrollWheelZoom: false });
      // Leaflet needs a view before it can draw lines or pins, so set it first
      map.fitBounds(L.latLngBounds(edge), { padding: [12, 12] });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | NAMRIA, PSA',
      }).addTo(map);
      L.geoJSON(shapes, {
        interactive: false,
        style: { color: '#0032a0', weight: 1, opacity: 0.5, fillOpacity: 0 },
      }).addTo(map);
      town = L.polyline(edge, { color: '#0032a0', weight: 3, interactive: false }).addTo(map);
      pins = L.featureGroup().addTo(map);
      places.forEach((p) => {
        // The same icon and colour as the group in the list, so the list is the map's legend
        p.pin = L.marker([p.lat, p.lng], {
          icon: L.divIcon({
            className: 'place-pin-box',
            html: `<span class="place-pin" style="background:${p.color}"><i class="bi bi-${p.icon}" aria-hidden="true"></i></span>`,
            iconSize: [26, 26],
            iconAnchor: [13, 13],
            popupAnchor: [0, -12],
          }),
          title: p.el.querySelector('h3').textContent.trim(),
        });
        // The popup holds the same name, kind, barangay and links as the list
        p.pin.bindPopup(() => {
          const card = document.createElement('div');
          card.className = 'place-popup';
          card.innerHTML = p.el.innerHTML;
          card.querySelector('.place-show').remove();
          return card;
        });
        p.pin.on('click', () => {
          select(p, false);
          p.el.scrollIntoView({ block: 'nearest' });
        });
      });
      filter();
      box.setAttribute('data-map-loaded', 'true');
    }
  });
})();
