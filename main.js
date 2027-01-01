// 냥비트 사이트의 움직임 — ① 고정 머리말 밑줄 ② 고른 앱 폴라로이드 뒤로 빼꼼하는 고양이 ③ 첫 화면의 입체 카드 ④ 발자국(PC 마우스·폰 스크롤).
// 내용은 HTML에 이미 있고(build.py가 언어별로 만든다), 여기서는 동작만 붙인다.

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ── 머리말: 내용 위로 스크롤되면 아래 선을 그어 경계를 보인다 ──
const nav = document.querySelector('.nav');
const onScrollNav = () => nav.classList.toggle('scrolled', scrollY > 8);
addEventListener('scroll', onScrollNav, { passive: true });
onScrollNav();

// ── 폰 하단 설치 바: 맨 위의 설치 버튼이 화면에 보이는 동안엔 접어 둬서 같은 버튼이 두 번 보이지 않게 한다 ──
// 처음엔 접혀(.away) 있고, 지켜볼 수 없는 브라우저(IntersectionObserver 없음)면 그냥 계속 보여 준다.
const ctaBar = document.querySelector('.cta-bar');
if (ctaBar && 'IntersectionObserver' in window) {
  const visible = new Set();
  const watcher = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
    ctaBar.classList.toggle('away', visible.size > 0);
  });
  document.querySelectorAll('.side .cta').forEach((el) => watcher.observe(el));
} else if (ctaBar) {
  ctaBar.classList.remove('away');
}

// ── 앱 화면 띠: 이전/다음 버튼과 "1–3 / 6" 위치 표시 ──
// 보이는 장이 3장 안팎이라 한 장 번호로는 어긋난다. 띠 안에 온전히 들어온 장의 범위를 보여 준다.
document.querySelectorAll('.shots').forEach((strip) => {
  const nav = strip.nextElementSibling;
  if (!nav || !nav.classList.contains('shots-nav')) return;
  const prev = nav.querySelector('.prev'), next = nav.querySelector('.next'), count = nav.querySelector('.count');
  const cards = [...strip.querySelectorAll('.shot')];
  const step = () => (cards[1] ? cards[1].offsetLeft - cards[0].offsetLeft : strip.clientWidth);
  const atEnd = () => strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 2;
  function sync() {
    const box = strip.getBoundingClientRect();
    // 살짝 기울인 장의 모서리 오차(8px)는 봐 준다
    const seen = cards.map((c, i) => [c.getBoundingClientRect(), i + 1]).filter(([r]) => r.left >= box.left - 8 && r.right <= box.right + 8).map(([, n]) => n);
    const first = seen[0] ?? 1, last = seen[seen.length - 1] ?? first;
    count.textContent = `${first === last ? first : `${first}–${last}`} / ${cards.length}`;
    prev.disabled = strip.scrollLeft <= 2;
    next.disabled = atEnd();
  }
  const go = (dir) => strip.scrollBy({ left: dir * step(), behavior: reduced ? 'auto' : 'smooth' });
  prev.addEventListener('click', () => go(-1));
  next.addEventListener('click', () => go(1));
  strip.addEventListener('scroll', sync, { passive: true });
  addEventListener('resize', sync);
  sync();
});

// ── 빼꼼: 앞 카드 뒤로 쏙 숨었다가, 고른 폴라로이드 윗변 뒤에서 얼굴과 손만 내민다 ──
// 그림 한 장(모아냥 고양이)으로 하려고 아래 절반은 카드에 가려지게 둔다 — 점프는 포즈가 하나라 스티커가 나는 것처럼 어색했다.
document.querySelectorAll('.cards').forEach((wrap) => {
  const sitter = wrap.querySelector('.sitter');
  const cards = [...wrap.querySelectorAll('.card')];
  let seat = null, quick = false; // quick: 폰에서 누른 것 — 곧 페이지가 넘어가니 빨리 빼꼼한다
  function spotFor(card) {
    const box = wrap.getBoundingClientRect();
    const r = card.getBoundingClientRect();
    const w = sitter.offsetWidth, h = sitter.offsetHeight;
    return { x: r.left - box.left + r.width * 0.68 - w / 2, y: r.top - box.top - h * 0.5, hide: h * 0.6 };
  }
  const at = (p, dy = 0) => `translate(${p.x}px, ${p.y + dy}px)`;
  function peekAt(card, first = false) {
    if (!card || (seat === card && !first)) return;
    // 옮겨 가는 도중에 다른 카드를 고르면, 지금 보이는 그 자리에서 가장 가까운 카드 뒤로 숨는다(순간이동 방지)
    let from = null;
    if (seat && !first) {
      const m = new DOMMatrixReadOnly(getComputedStyle(sitter).transform);
      const far = (p) => Math.hypot(p.x - m.e, p.y - m.f);
      const near = cards.map(spotFor).reduce((a, b) => (far(b) < far(a) ? b : a));
      from = { x: m.e, y: m.f, down: near.y + near.hide - m.f };
    }
    seat = card;
    const to = spotFor(card);
    sitter.style.visibility = 'visible';
    sitter.getAnimations().forEach((a) => a.cancel());
    sitter.style.transform = at(to);
    if (reduced) return;
    const frames = from ? [{ transform: at(from) }, { transform: at(from, from.down), offset: 0.3 }] : [];
    frames.push({ transform: at(to, to.hide), offset: from ? 0.31 : 0 }, { transform: at(to, -5), offset: 0.85 }, { transform: at(to) });
    sitter.animate(frames, { duration: quick ? 300 : from ? 640 : 520, easing: 'ease-out' });
  }
  cards.forEach((card) => {
    card.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') peekAt(card); });
    card.addEventListener('focus', () => peekAt(card));
    // 폰: 호버가 없으니 누르면 고양이가 먼저 옮겨 가 빼꼼한 뒤 페이지로 넘어간다(이미 앉은 카드는 바로 넘어감).
    // 자리 비교는 누른 순간에 해 둔다 — 탭하면 focus가 먼저 와서 click 때는 고양이가 이미 이 카드에 있다.
    let touched = false;
    card.addEventListener('pointerdown', (e) => { quick = e.pointerType !== 'mouse'; touched = quick && seat !== card; });
    card.addEventListener('click', (e) => {
      if (!touched || reduced) return;
      peekAt(card);
      if (!card.href) return; // "다음 앱" 카드는 링크가 아니라 빼꼼만
      e.preventDefault();
      setTimeout(() => { location.href = card.href; }, 300);
    });
  });
  addEventListener('resize', () => { if (seat) sitter.style.transform = at(spotFor(seat)); });
  // 그림 크기를 알아야 자리를 계산할 수 있다. 보이는 그림은 CSS(content)가 낮·밤에 맞춰 바꿔 끼운 것이라
  // load 신호로는 알 수 없어서(높이 0으로 계산돼 카드 뒤에 숨었다), 실제 높이가 생길 때까지 지켜본다.
  const sized = new ResizeObserver(() => {
    if (!sitter.offsetHeight) return;
    sized.disconnect();
    // 첫 카드가 다 놓인 뒤에 자리를 잰다
    Promise.allSettled(cards[0].getAnimations().map((a) => a.finished)).then(() => peekAt(seat || cards[0], true));
  });
  sized.observe(sitter);
});

// ── 입체 카드: PC는 마우스 쪽으로, 폰은 스크롤 위치에 따라 기운다 ──
{
  const cards = [...document.querySelectorAll('.home .card')];
  const tilt = (card, rx, ry) => { card.style.setProperty('--rx', rx); card.style.setProperty('--ry', ry); };
  if (!reduced) cards.forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      tilt(card, (0.5 - y) * 26, (x - 0.5) * 30);
      card.style.setProperty('--gx', x * 100 + '%');
      card.style.setProperty('--gy', y * 100 + '%');
    });
    card.addEventListener('pointerleave', () => ['--rx', '--ry'].forEach((p) => card.style.removeProperty(p)));
  });
  if (!reduced && matchMedia('(hover: none)').matches) {
    // 화면 위쪽 카드는 뒤로, 아래쪽 카드는 앞으로 눕는다. 좌우 기울기는 CSS 기본값 그대로
    // 화면을 새로 그릴 때 한 번만, 위치를 모두 잰 다음 보이는 카드만 바꾼다(재고 바꾸기를 번갈아 하면 버벅인다)
    let waiting = false;
    const roll = () => {
      waiting = false;
      const spots = cards.map((card) => card.getBoundingClientRect());
      spots.forEach((r, i) => {
        if (r.bottom < 0 || r.top > innerHeight) return;
        const p = (r.top + r.height / 2) / innerHeight - 0.5;
        cards[i].style.setProperty('--rx', Math.max(-1, Math.min(1, p * 2)) * -14);
      });
    };
    addEventListener('scroll', () => { if (!waiting) { waiting = true; requestAnimationFrame(roll); } }, { passive: true });
    roll();
    addEventListener('touchstart', () => {}, { passive: true }); // 아이폰 사파리는 이게 있어야 누르는 느낌(:active)이 켜진다
  }
}

// ── 발자국 ──
const PAW = '<svg viewBox="0 0 24 24"><ellipse cx="12" cy="15.5" rx="5.6" ry="4.8"/><circle cx="5.2" cy="9.6" r="2.3"/><circle cx="9.4" cy="5.6" r="2.4"/><circle cx="14.6" cy="5.6" r="2.4"/><circle cx="18.8" cy="9.6" r="2.3"/></svg>';
function paw(x, y, deg) {
  const el = document.createElement('span');
  el.className = 'paw';
  el.innerHTML = PAW;
  el.style.left = x - 10 + 'px';
  el.style.top = y - 10 + 'px';
  el.style.setProperty('--t', `rotate(${deg}deg)`);
  document.body.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}

// PC: 마우스가 지나간 자리에 왼발·오른발 번갈아 찍는다. 글자·링크·버튼 위에서만 안 찍는다 —
// 앱 페이지는 화면 대부분이 앱 화면 그림이라 그림까지 막으면 발자국이 거의 안 보였다.
// 글자는 "글자 상자 안"이 아니라 "실제 글자 위"인지로 본다 — 제목 상자는 화면 폭 끝까지 늘어나 있어서,
// 상자로 막으면 제목 오른쪽 빈 곳에서도 발자국이 안 찍혔다.
function overInk(e) {
  if (e.target.closest('.say span, .pill, a, button, table, .nav')) return true;
  const c = document.caretRangeFromPoint ? document.caretRangeFromPoint(e.clientX, e.clientY)
    : document.caretPositionFromPoint && document.caretPositionFromPoint(e.clientX, e.clientY);
  const node = c && (c.startContainer || c.offsetNode);
  if (!node || node.nodeType !== 3) return false;
  const r = document.createRange();
  r.selectNodeContents(node);
  return [...r.getClientRects()].some((b) => e.clientX > b.left - 6 && e.clientX < b.right + 6 && e.clientY > b.top - 6 && e.clientY < b.bottom + 6);
}
let last = null, side = 1;
addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse' || reduced) return;
  if (overInk(e)) { last = null; return; }
  const x = e.pageX, y = e.pageY;
  if (!last) { last = { x, y }; return; }
  const dx = x - last.x, dy = y - last.y;
  if (Math.hypot(dx, dy) < 44) return;
  const ang = Math.atan2(dy, dx);
  side = -side;
  paw(x - Math.sin(ang) * 8 * side, y + Math.cos(ang) * 8 * side, ang * 180 / Math.PI + 90);
  last = { x, y };
});

// 폰: 손가락을 따라가면 안 된다 — 쓸어내리면 페이지도 같이 움직여 페이지 기준 손가락 위치가 거의 그대로고,
// 손을 뗀 뒤 미끄러지는 스크롤 동안엔 터치 신호가 아예 안 온다(실기기에서 1개만 찍히거나 들쭉날쭉했다).
// 대신 스크롤한 거리만큼 고양이가 화면 오른쪽(스크롤 막대 쪽) 여백을 따라 걸어간 것처럼 찍는다.
const STEP = 70;
let walked = scrollY, foot = 1;
addEventListener('scroll', () => {
  if (reduced || !matchMedia('(hover: none)').matches) { walked = scrollY; return; }
  while (Math.abs(scrollY - walked) >= STEP) {
    const down = scrollY > walked;
    walked += down ? STEP : -STEP;
    foot = -foot;
    const y = walked + innerHeight * 0.62; // 화면 아래쪽 2/3 지점 — 엄지에 안 가리는 높이
    paw(document.documentElement.clientWidth - 22 + Math.sin(y / 260) * 5 + foot * 6, y, down ? 180 : 0);
  }
}, { passive: true });
