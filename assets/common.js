// Shared navigation, pager, tabs, quiz helper, code-copy button. No external deps; works offline.
const PAGES = [
  { f: 'index.html', t: '学习路线图', lv: '' },
  { f: '01-basics-why-rust.html', t: '01 为什么学 Rust', lv: '基础班' },
  { f: '02-basics-ownership.html', t: '02 所有权、借用与生命周期', lv: '基础班' },
  { f: '03-basics-types-errors.html', t: '03 类型系统与错误处理', lv: '基础班' },
  { f: '03b-basics-std-toolbox.html', t: '03B 标准库工具箱', lv: '基础班' },
  { f: '04-basics-vs-java-python.html', t: '04 Rust vs Java vs Python', lv: '基础班' },
  { f: '05-advanced-concurrency-async.html', t: '05 并发与异步', lv: '进阶班' },
  { f: '06-advanced-traits-smartptr-macros.html', t: '06 trait、智能指针与宏', lv: '进阶班' },
  { f: '07-advanced-engineering.html', t: '07 工程化', lv: '进阶班' },
  { f: '08-practice-migration-strategy.html', t: '08 迁移策略', lv: '落地班' },
  { f: '09-lab-pyo3-hotspot.html', t: '09 实操：PyO3 热点加速', lv: '落地班' },
  { f: '10-lab-cli-rewrite.html', t: '10 实操：CLI 重写', lv: '落地班' },
  { f: '11-lab-service-axum-vs-fastapi.html', t: '11 实操：Axum vs FastAPI', lv: '落地班' },
  { f: '12-practice-complex-project-assessment.html', t: '12 复杂项目迁移评估', lv: '落地班' },
  { f: '13-lab-complex-benchmark.html', t: '13 实操：复杂项目基准', lv: '落地班' },
  { f: '14-advanced-reading.html', t: '14 进阶阅读', lv: '延伸' },
];
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function seg(btns, onSel) {
  btns.forEach(b => b.addEventListener('click', () => {
    btns.forEach(x => x.classList.remove('on')); b.classList.add('on'); onSel(b);
  }));
}
(function buildNav() {
  const here = location.pathname.split('/').pop() || 'index.html';
  const nav = document.createElement('nav');
  nav.className = 'side';
  let h = '<a class="brand" href="index.html">Rust 学习课程</a>';
  let lastLv = null;
  PAGES.forEach(p => {
    if (p.lv && p.lv !== lastLv) { h += `<div class="lv">${p.lv}</div>`; lastLv = p.lv; }
    h += `<a class="pg${p.f === here ? ' on' : ''}" href="${p.f}">${p.t}</a>`;
  });
  nav.innerHTML = h;
  document.body.prepend(nav);
  // Mobile top bar (shown <=900px via CSS): collapsible menu built from PAGES.
  const bar = document.createElement('header');
  bar.className = 'topbar';
  const cur = PAGES.find(p => p.f === here) || PAGES[0];
  let m = '<button type="button" class="menu-btn" aria-expanded="false" aria-controls="mnav">☰ 目录</button>' +
          `<a class="tb-title" href="index.html">${cur.t}</a>` +
          '<nav id="mnav" class="mnav" aria-label="课程目录" hidden>';
  PAGES.forEach(p => { m += `<a href="${p.f}"${p.f === here ? ' class="on" aria-current="page"' : ''}>${p.t}</a>`; });
  bar.innerHTML = m + '</nav>';
  document.body.prepend(bar);
  const mb = bar.querySelector('.menu-btn'), mn = bar.querySelector('#mnav');
  const setMenu = open => { mn.hidden = !open; mb.setAttribute('aria-expanded', open); };
  mb.addEventListener('click', () => setMenu(mn.hidden));
  bar.addEventListener('keydown', e => { if (e.key === 'Escape' && !mn.hidden) { setMenu(false); mb.focus(); } });
  matchMedia('(min-width:901px)').addEventListener('change', e => { if (e.matches) setMenu(false); });
  const main = document.querySelector('main');
  const i = PAGES.findIndex(p => p.f === here);
  if (main && i >= 0) {
    const prev = PAGES[i - 1], next = PAGES[i + 1];
    const pg = document.createElement('div');
    pg.className = 'pager';
    pg.innerHTML = (prev ? `<a href="${prev.f}">← ${prev.t}</a>` : '<span></span>') +
                   (next ? `<a href="${next.f}">${next.t} →</a>` : '<span></span>');
    main.appendChild(pg);
  }
})();
document.addEventListener('DOMContentLoaded', () => {
  // Wrap tables in a horizontal scroller so wide tables never widen the page.
  $$('main table').forEach(t => {
    if (t.parentElement.classList.contains('tw')) return;
    const w = document.createElement('div');
    w.className = 'tw'; w.tabIndex = 0; w.setAttribute('role', 'region'); w.setAttribute('aria-label', '表格（可横向滚动）');
    t.replaceWith(w); w.appendChild(t);
  });
  // Quiz: <div class="quiz" data-answer="1"><b>Q</b><button class="btn opt">..</button>...<div class="qe">explain</div></div>
  $$('.quiz').forEach(q => {
    const ans = +q.dataset.answer;
    const ex = q.querySelector('.qe');
    if (ex) ex.style.display = 'none';
    q.querySelectorAll('.opt').forEach((o, i) => o.addEventListener('click', () => {
      q.querySelectorAll('.opt').forEach(x => x.classList.remove('right', 'wrong'));
      o.classList.add(i === ans ? 'right' : 'wrong');
      if (ex) ex.style.display = 'block';
    }));
  });
  // Tabs: <div class="codetabs"><div class="tabbar"><button class="btn" data-lang="java">Java</button>..</div>
  //       <div class="tabpane" data-lang="java"><pre><code>..</code></pre></div>..</div>
  $$('.codetabs').forEach(box => {
    const btns = [...box.querySelectorAll('.tabbar .btn')];
    const panes = [...box.querySelectorAll('.tabpane')];
    const show = lang => {
      btns.forEach(b => b.classList.toggle('on', b.dataset.lang === lang));
      panes.forEach(p => p.classList.toggle('on', p.dataset.lang === lang));
    };
    btns.forEach(b => b.addEventListener('click', () => show(b.dataset.lang)));
    if (btns[0]) show(btns[0].dataset.lang);
  });
  // Copy button on every <pre>.
  $$('pre').forEach(pre => {
    const b = document.createElement('button');
    b.className = 'btn copy'; b.type = 'button'; b.textContent = '复制';
    b.addEventListener('click', async () => {
      const text = (pre.querySelector('code') || pre).textContent;
      try { await navigator.clipboard.writeText(text); }
      catch (e) {
        const t = document.createElement('textarea'); t.value = text;
        document.body.appendChild(t); t.select();
        try { document.execCommand('copy'); } catch (_) {}
        t.remove();
      }
      b.textContent = '已复制'; setTimeout(() => { b.textContent = '复制'; }, 1500);
    });
    pre.appendChild(b);
  });
});
