/* Better Duero - weather card on the home page.
   Adapted from Better Solano (MIT, Ramon Logan Jr.). Unlike the original, it never shows
   sample numbers: when the forecast cannot be loaded, it says so. */

(function () {
  'use strict';

  const CACHE_KEY = 'betterduero_weather';
  const CACHE_TTL = 30 * 60 * 1000;
  const TIMEOUT = 10000;
  // Map pin on the municipal website
  const PLACE = { lat: 9.7087, lon: 124.4056 };

  // WMO weather codes used by Open-Meteo: [string key, icon]
  const CODES = {
    0: ['wx-clear', 'bi-sun-fill'],
    1: ['wx-mainly-clear', 'bi-cloud-sun-fill'],
    2: ['wx-partly', 'bi-cloud-sun-fill'],
    3: ['wx-overcast', 'bi-clouds-fill'],
    45: ['wx-fog', 'bi-cloud-fog-fill'],
    48: ['wx-fog', 'bi-cloud-fog-fill'],
    51: ['wx-drizzle', 'bi-cloud-drizzle-fill'],
    53: ['wx-drizzle', 'bi-cloud-drizzle-fill'],
    55: ['wx-drizzle', 'bi-cloud-drizzle-fill'],
    61: ['wx-rain-light', 'bi-cloud-rain-fill'],
    63: ['wx-rain', 'bi-cloud-rain-fill'],
    65: ['wx-rain-heavy', 'bi-cloud-rain-heavy-fill'],
    80: ['wx-rain-light', 'bi-cloud-rain-fill'],
    81: ['wx-rain', 'bi-cloud-rain-fill'],
    82: ['wx-rain-heavy', 'bi-cloud-rain-heavy-fill'],
    95: ['wx-storm', 'bi-cloud-lightning-rain-fill'],
    96: ['wx-storm', 'bi-cloud-lightning-rain-fill'],
    99: ['wx-storm', 'bi-cloud-lightning-rain-fill'],
  };
  const UNKNOWN = ['', 'bi-cloud'];

  const t = (key) => (window.t ? window.t(key) : key);

  function readCache() {
    try {
      const entry = JSON.parse(localStorage.getItem(CACHE_KEY));
      return entry && Date.now() < entry.expiresAt ? entry.data : null;
    } catch (e) {
      return null;
    }
  }

  function writeCache(data) {
    try {
      localStorage.setItem(CACHE_KEY, JSON.stringify({ data, expiresAt: Date.now() + CACHE_TTL }));
    } catch (e) {
      // Storage blocked or full: the next visit simply asks again.
    }
  }

  async function fetchWeather() {
    const cached = readCache();
    if (cached) return cached;

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT);
    const params = new URLSearchParams({
      latitude: PLACE.lat,
      longitude: PLACE.lon,
      current: 'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
      hourly: 'temperature_2m,weather_code',
      timezone: 'Asia/Manila',
      forecast_hours: 4,
    });
    try {
      const response = await fetch(`https://api.open-meteo.com/v1/forecast?${params}`, {
        signal: controller.signal,
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const api = await response.json();
      const data = {
        temperature: Math.round(api.current.temperature_2m),
        humidity: api.current.relative_humidity_2m,
        wind: Math.round(api.current.wind_speed_10m),
        code: api.current.weather_code,
        hours: api.hourly.time.slice(0, 4).map((time, i) => ({
          hour: Number(time.slice(11, 13)),
          temperature: Math.round(api.hourly.temperature_2m[i]),
          code: api.hourly.weather_code[i],
        })),
      };
      writeCache(data);
      return data;
    } finally {
      clearTimeout(timer);
    }
  }

  const hourLabel = (hour) => `${hour % 12 || 12} ${hour < 12 ? 'AM' : 'PM'}`;

  // Every value below is a number or one of our own strings, so building HTML is safe here.
  function render(box, data) {
    const [conditionKey, icon] = CODES[data.code] || UNKNOWN;
    const hours = data.hours
      .map(
        (h) => `
        <div class="weather-hour" role="listitem">
          <span class="weather-hour-time">${hourLabel(h.hour)}</span>
          <i class="bi ${(CODES[h.code] || UNKNOWN)[1]}" aria-hidden="true"></i>
          <span class="weather-hour-temp">${h.temperature}°</span>
        </div>`
      )
      .join('');
    box.innerHTML = `
      <div class="weather-widget">
        <div class="weather-current">
          <div class="weather-current-icon" aria-hidden="true"><i class="bi ${icon}"></i></div>
          <div class="weather-current-info">
            <div class="weather-current-temp">${data.temperature}°C</div>
            ${conditionKey ? `<div class="weather-current-condition" data-i18n="${conditionKey}">${t(conditionKey)}</div>` : ''}
            <div class="weather-current-location">
              <i class="bi bi-geo-alt" aria-hidden="true"></i> Duero, Bohol
            </div>
          </div>
        </div>
        <div class="weather-stats">
          <div class="weather-stat">
            <i class="bi bi-droplet" aria-hidden="true"></i><span>${data.humidity}%</span>
          </div>
          <div class="weather-stat">
            <i class="bi bi-wind" aria-hidden="true"></i><span>${data.wind} km/h</span>
          </div>
        </div>
        <div class="weather-hourly" role="list">${hours}</div>
      </div>`;
    box.setAttribute('data-weather-loaded', 'true');
  }

  function renderUnavailable(box) {
    box.innerHTML = `
      <div class="weather-error">
        <div class="weather-error-content">
          <i class="bi bi-cloud-slash" aria-hidden="true"></i>
          <p data-i18n="weather-unavailable">${t('weather-unavailable')}</p>
          <button type="button" class="btn btn-sm btn-primary weather-retry-btn">
            <i class="bi bi-arrow-clockwise" aria-hidden="true"></i>
            <span data-i18n="weather-retry">${t('weather-retry')}</span>
          </button>
        </div>
      </div>`;
    box.setAttribute('data-weather-loaded', 'unavailable');
    box.querySelector('button').addEventListener('click', () => load(box));
  }

  async function load(box) {
    try {
      render(box, await fetchWeather());
    } catch (error) {
      console.warn('Weather not available:', error.message);
      renderUnavailable(box);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    const box = document.getElementById('weather-container');
    if (box) load(box);
  });
})();
