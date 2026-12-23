/* Better Duero - barangay boundaries on a Leaflet map.
   The page lists every barangay in plain HTML, so nothing is lost when the map cannot load. */

(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', async () => {
    const box = document.getElementById('barangay-map');
    if (!box) return;
    const base = document.documentElement.getAttribute('data-base') || '';

    try {
      if (typeof L === 'undefined') throw new Error('Leaflet did not load');
      const response = await fetch(`${base}data/barangay-boundaries.geojson`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const shapes = await response.json();

      box.textContent = '';
      const map = L.map(box, { scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> | NAMRIA, PSA',
      }).addTo(map);

      const layer = L.geoJSON(shapes, {
        style: { color: '#0032a0', weight: 2, fillColor: '#0077be', fillOpacity: 0.15 },
        onEachFeature(feature, shape) {
          const card = document.getElementById(`brgy-${feature.properties.psgc}`);
          shape.bindTooltip(feature.properties.name, { sticky: true });
          shape.on({
            mouseover: () => shape.setStyle({ fillOpacity: 0.4 }),
            mouseout: () => layer.resetStyle(shape),
            click: () => {
              if (!card) return;
              card.scrollIntoView({ block: 'center' });
              card.focus({ preventScroll: true });
            },
          });
        },
      }).addTo(map);
      map.fitBounds(layer.getBounds(), { padding: [12, 12] });
      box.setAttribute('data-map-loaded', 'true');
    } catch (error) {
      console.warn('Barangay map not available:', error.message);
      box.setAttribute('data-map-loaded', 'unavailable');
    }
  });
})();
