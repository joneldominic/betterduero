/* Better Duero - filters for the national budget lines.
   All lines are in the page already. The filters only show or hide them, and the count
   always says how many of the total are on screen. */

(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('budget-filters');
    if (!form) return;
    const lines = Array.from(document.querySelectorAll('.budget-line'));
    const shown = document.getElementById('budget-shown');
    const none = document.getElementById('budget-none');
    const { q, year, show } = form.elements;

    const plain = (text) =>
      text
        .toLowerCase()
        .replace(/[^a-z0-9ñ]+/g, ' ')
        .trim();

    function apply() {
      const words = plain(q.value).split(' ').filter(Boolean);
      let count = 0;
      lines.forEach((line) => {
        const title = plain(line.querySelector('h3').textContent);
        const visible =
          words.every((word) => title.includes(word)) &&
          (!year.value || line.dataset.years.split(' ').includes(year.value)) &&
          (!show.value || line.dataset.flagged === show.value);
        line.hidden = !visible;
        if (visible) count += 1;
      });
      shown.textContent = count;
      none.hidden = count > 0;
    }

    // Links from the barangay list open with ?q=Itum
    q.value = new URLSearchParams(window.location.search).get('q') || '';
    form.hidden = false;
    form.addEventListener('submit', (event) => event.preventDefault());
    form.addEventListener('input', apply);
    form.addEventListener('reset', () => setTimeout(apply));
    apply();
  });
})();
