// Mobile menu open/close
(function () {
  var btn = document.querySelector('.menu-toggle');
  var menu = document.getElementById('menu');
  if (!btn || !menu) return;
  btn.addEventListener('click', function () {
    var open = menu.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();

// Keep the footer year current
(function () {
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();

// Gallery: category filter + larger preview
(function () {
  var grid = document.querySelector('.gallery-grid');
  if (!grid) return;
  var items = grid.querySelectorAll('figure');

  document.querySelectorAll('.filters button').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.filters button').forEach(function (x) { x.classList.remove('active'); });
      b.classList.add('active');
      var cat = b.dataset.cat;
      items.forEach(function (f) { f.style.display = (cat === 'all' || f.dataset.cat === cat) ? '' : 'none'; });
    });
  });

  var box = document.querySelector('.lightbox');
  if (!box) return;
  var img = box.querySelector('img');
  var cap = box.querySelector('p');
  function close() { box.classList.remove('open'); img.src = ''; }
  items.forEach(function (f) {
    f.setAttribute('tabindex', '0');
    function open() {
      var i = f.querySelector('img');
      img.src = i.src; img.alt = i.alt;
      cap.textContent = f.dataset.caption || '';
      box.classList.add('open');
      box.querySelector('button').focus();
    }
    f.addEventListener('click', open);
    f.addEventListener('keydown', function (e) { if (e.key === 'Enter') open(); });
  });
  box.querySelector('button').addEventListener('click', close);
  box.addEventListener('click', function (e) { if (e.target === box) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
})();
