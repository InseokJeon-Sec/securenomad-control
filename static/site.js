// Control First: 찾기·걸러 보기·밝게/어둡게. 저장소(localStorage)는 테마에만 쓰고 실패해도 동작한다.
(function () {
  var root = document.documentElement;
  function saved() { try { return localStorage.getItem('theme'); } catch (_) { return null; } }
  function save(v) { try { localStorage.setItem('theme', v); } catch (_) {} }
  var mode = saved() || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  root.dataset.theme = mode;

  document.addEventListener('DOMContentLoaded', function () {
    var btn = document.querySelector('.theme');
    function label() {
      var dark = root.dataset.theme === 'dark';
      btn.setAttribute('aria-label', dark ? '밝게 보기' : '어둡게 보기');
      btn.title = btn.getAttribute('aria-label');
    }
    label();
    btn.addEventListener('click', function () {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      save(root.dataset.theme);
      label();
    });

    var q = document.getElementById('q');
    var buttons = Array.prototype.slice.call(document.querySelectorAll('.filters button'));
    var rows = Array.prototype.slice.call(document.querySelectorAll('.row'));
    var count = document.querySelector('.count');
    var flag = '';

    function apply() {
      var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      rows.forEach(function (r) {
        var ok = (!flag || r.dataset.flag === flag) && words.every(function (w) { return r.dataset.key.indexOf(w) !== -1; });
        r.hidden = !ok;
        if (ok) shown++;
      });
      // 보이는 줄이 없는 묶음은 제목까지 숨긴다
      document.querySelectorAll('.area').forEach(function (a) {
        a.hidden = !a.querySelector('.row:not([hidden])');
      });
      count.textContent = (words.length || flag) ? shown + '개 항목' : '';
    }
    q.addEventListener('input', apply);
    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        flag = b.dataset.f;
        buttons.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        apply();
      });
    });
  });
})();
