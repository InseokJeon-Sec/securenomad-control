// Control First: 찾기·걸러 보기·밝게/어둡게. 저장소(localStorage)는 테마에만 쓰고 실패해도 동작한다.
// 찾기·걸러 보기 상태는 주소(?q=…&f=…)에 남겨 그대로 공유할 수 있다.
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

    // 행 종류: ISMS-P 항목 / ISO 조항·통제 / 법령 카드
    function kind(r) { return r.id.slice(0, r.id.indexOf('-')); }
    var KIND = { isms: 'ISMS-P 항목', iso: 'ISO 조항·통제', law: '법령' };

    function match(r) {
      if (!flag) return true;
      if (flag === 'isms' || flag === 'p') return r.dataset.scope === flag;
      if (flag === 'enh') return !!r.querySelector('.flag.enh');
      return r.dataset.flag === flag;
    }

    function remember() {
      try {
        var p = new URLSearchParams();
        if (q.value.trim()) p.set('q', q.value.trim());
        if (flag) p.set('f', flag);
        var s = p.toString();
        history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
      } catch (_) {}
    }

    function apply(keep) {
      var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      var shown = { isms: 0, iso: 0, law: 0 };
      rows.forEach(function (r) {
        var ok = match(r) && words.every(function (w) { return r.dataset.key.indexOf(w) !== -1; });
        r.hidden = !ok;
        if (ok) shown[kind(r)]++;
      });
      // 보이는 줄이 없는 묶음은 제목까지 숨긴다
      document.querySelectorAll('.area').forEach(function (a) {
        a.hidden = !a.querySelector('.row:not([hidden])');
      });
      if (words.length || flag) {
        var parts = Object.keys(KIND).filter(function (k) { return shown[k]; })
          .map(function (k) { return KIND[k] + ' ' + shown[k] + '개'; });
        count.textContent = parts.length ? parts.join(' · ') : '찾은 항목이 없습니다';
      } else {
        count.textContent = '';
      }
      if (!keep) remember();
    }

    function pick(f) {
      flag = f;
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.f === f)); });
    }

    q.addEventListener('input', function () { apply(); });
    buttons.forEach(function (b) {
      b.addEventListener('click', function () { pick(b.dataset.f); apply(); });
    });

    // 주소에 담긴 상태로 시작
    try {
      var p = new URLSearchParams(location.search);
      if (p.get('q')) q.value = p.get('q');
      var f = p.get('f') || '';
      if (buttons.some(function (b) { return b.dataset.f === f; })) pick(f);
      if (p.get('q') || f) apply(true);
    } catch (_) {}
  });
})();
