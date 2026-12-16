/* 第一块试玩：一间战斗房 · 30 秒 · 活着清场
   只包在 c-slice-a2.html 外面，不改游戏内部逻辑。 */
(() => {
  window.__TRIAL__ = true;
  const TRIAL_SECONDS = 30;
  let active = false, ended = false, left = TRIAL_SECONDS, lastFrame = 0, raf = 0;
  let hud, leftEl, endEl, endBody;

  const css = document.createElement('style');
  css.textContent = `
    #trialHud{position:absolute;left:50%;top:48px;transform:translateX(-50%);display:flex;align-items:baseline;gap:9px;
      padding:5px 12px;border-radius:10px;background:rgba(18,11,7,.74);border:1px solid rgba(255,211,107,.34);
      color:#f4e4cc;font:700 12px "Microsoft YaHei",system-ui,sans-serif;letter-spacing:1px;
      text-shadow:0 1px 2px rgba(0,0,0,.85);box-shadow:0 3px 10px rgba(0,0,0,.32);z-index:8}
    #trialHud b{font-size:21px;line-height:1;color:#ffd36b;min-width:36px;text-align:right;font-variant-numeric:tabular-nums}
    #trialHud.low b{color:#ff7a6b}
    #trialEnd{position:absolute;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;
      gap:10px;background:rgba(6,5,10,.82);z-index:30;color:#f4e4cc;text-align:center;
      font-family:"Microsoft YaHei",system-ui,sans-serif}
    #trialEnd.show{display:flex}
    #trialEnd h1{margin:0;font-size:38px;letter-spacing:4px;color:#ff8f7a}
    #trialEnd p{margin:0;font-size:14px;line-height:1.9;opacity:.9}
    #trialEnd .k{color:#ffd36b}
  `;
  document.head.appendChild(css);

  function makeUI() {
    hud = document.createElement('div');
    hud.id = 'trialHud';
    hud.innerHTML = '<b id="trialLeft">30</b><span>秒 · 清掉这间房</span>';
    document.getElementById('hud').appendChild(hud);
    leftEl = document.getElementById('trialLeft');

    endEl = document.createElement('div');
    endEl.id = 'trialEnd';
    endEl.innerHTML = '<h1>30 秒到</h1><p id="trialEndBody"></p><p>按 <span class="k">R</span> 再来一次</p>';
    document.getElementById('wrap').appendChild(endEl);
    endBody = document.getElementById('trialEndBody');
  }

  function tick(t) {
    if (!active) return;
    if (!lastFrame) lastFrame = t;
    const dt = Math.min(0.1, (t - lastFrame) / 1000);
    lastFrame = t;
    left = Math.max(0, left - dt);
    leftEl.textContent = String(Math.ceil(left));
    hud.classList.toggle('low', left <= 10);
    const p = window.__g && window.__g.player;
    if (p && p.hp <= 0) { endTrial('dead'); return; }
    if (left <= 0) { endTrial('time'); return; }
    raf = requestAnimationFrame(tick);
  }

  function endTrial(reason) {
    if (ended) return;
    active = false;
    ended = true;
    cancelAnimationFrame(raf);
    hud.style.display = 'none';
    const p = window.__g && window.__g.player;
    const kills = p ? p.kills : 0;
    const hp = p ? Math.max(0, Math.round(p.hp)) : 0;
    const elapsed = Math.max(0, Math.round(TRIAL_SECONDS - left));
    const h1 = endEl.querySelector('h1');
    if (reason === 'dead') {
      if (h1) h1.textContent = '你倒了';
      endBody.innerHTML = '坚持了 <span class="k">' + elapsed + '</span> 秒 · 击杀 <span class="k">' + kills + '</span><br>' +
        '这一间房就是第一块的全部内容：三只熔渣兽、一套能打出来的元素反应。按 R 再来。';
    } else {
      if (h1) h1.textContent = '30 秒到';
      endBody.innerHTML = '击杀 <span class="k">' + kills + '</span> · 剩余生命 <span class="k">' + hp + '</span><br>' +
        '这 30 秒就是第一块的全部内容：一间房、三只熔渣兽、一套能打出来的元素反应。';
    }
    endEl.classList.add('show');
  }

  function begin() {
    if (!window.__g || !window.__g.player) {
      setTimeout(begin, 120);
      return;
    }
    // 先把首屏说明按掉（合成一次按键），再重开进战斗房
    const ov = document.getElementById('overlay');
    if (ov && ov.classList.contains('show')) {
      dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyX', bubbles: true }));
    }
    window.__g.restart();
    window.__g.enterRoom(1, 0);
    window.__g.player.hp = 300;
    window.__g.player.maxHp = 300;
    window.__g.player.grace = 0.8;
    window.__g.updateHUD();
    active = true; ended = false; left = TRIAL_SECONDS; lastFrame = 0;
    hud.style.display = 'flex';
    endEl.classList.remove('show');
    leftEl.textContent = String(TRIAL_SECONDS);
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(tick);
  }

  addEventListener('keydown', (e) => {
    if (e.code === 'KeyR') {
      setTimeout(begin, 60);
    }
  });

  makeUI();
  setTimeout(begin, 900);
})();
