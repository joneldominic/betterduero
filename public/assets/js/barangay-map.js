/* Better Duero - barangay boundaries on a Leaflet map.
   Clicking a barangay opens its page. With codes in data-psgc, the map colors those.
   The barangays page lists every one in plain HTML, so nothing is lost when the map cannot load. */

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

  document.addEventListener('DOMContentLoaded', () => {
    const box = document.getElementById('barangay-map');
    if (!box) return;
    // The map is the heaviest part of a page, so it waits until the visitor is near it
    if (!('IntersectionObserver' in window)) return draw(box);
    const near = new IntersectionObserver(
      (entries) => {
        if (!entries.some((entry) => entry.isIntersecting)) return;
        near.disconnect();
        draw(box);
      },
      { rootMargin: '300px' }
    );
    near.observe(box);
  });

  async function draw(box) {
    const base = document.documentElement.getAttribute('data-base') || '';

    try {
      const [response] = await Promise.all([
        fetch(`${base}data/barangay-boundaries.geojson`),
        add('link', { rel: 'stylesheet', href: `${LEAFLET}.css`, integrity: HASH.css }),
        add('script', { src: `${LEAFLET}.js`, integrity: HASH.js }),
      ]);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const shapes = await response.json();

      box.textContent = '';
      const map = L.map(box, { scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> | NAMRIA, PSA',
      }).addTo(map);

      const town = box.dataset.psgc === 'all';
      const here = (box.dataset.psgc || '').split(' ').filter(Boolean);
      const page = `${base}government/barangays/`;
      const focus = L.featureGroup();
      const layer = L.geoJSON(shapes, {
        // The barangays this page is about are orange, the others stay blue
        style: (feature) =>
          town
            ? { color: '#9a3412', weight: 1, opacity: 0.45, fillColor: '#f97316', fillOpacity: 0.3 }
            : here.includes(feature.properties.psgc)
            ? { color: '#9a3412', weight: 4, fillColor: '#f97316', fillOpacity: 0.5 }
            : { color: '#0032a0', weight: 2, fillColor: '#0077be', fillOpacity: here.length ? 0.08 : 0.15 },
        onEachFeature(feature, shape) {
          const { name, psgc } = feature.properties;
          shape.bindTooltip(name, { sticky: true });
          const slug = name.toLowerCase().replace(/ /g, '-');
          if (here.includes(psgc)) focus.addLayer(shape);
          // Already on this barangay's own page
          if (window.location.pathname.includes(`/barangays/${slug}`)) return;
          shape.on({
            mouseover: () => shape.setStyle({ fillOpacity: 0.4 }),
            mouseout: () => layer.resetStyle(shape),
            click: () => {
              window.location.href = `${page}${slug}/`;
            },
          });
        },
      }).addTo(map);
      // Always all of Duero, so people can see where a barangay is in the town
      map.fitBounds(layer.getBounds(), { padding: [12, 12] });
      // Drawn last, so the neighbours' lines do not cover its outline
      focus.bringToFront();
      if (town) {
        // "outline" in the boundary file is the outer edge of all 21 barangays together
        const edge = shapes.outline.map(([lng, lat]) => [lat, lng]);
        L.polyline(edge, { color: '#9a3412', weight: 4, interactive: false }).addTo(map);
      }
      if (box.dataset.pin) {
        L.circleMarker(box.dataset.pin.split(',').map(Number), {
          radius: 8,
          color: '#ffffff',
          weight: 3,
          fillColor: '#0032a0',
          fillOpacity: 1,
          interactive: false,
        }).addTo(map);
      }
      box.setAttribute('data-map-loaded', 'true');
    } catch (error) {
      console.warn('Barangay map not available:', error.message);
      box.setAttribute('data-map-loaded', 'unavailable');
    }
  }
})();
