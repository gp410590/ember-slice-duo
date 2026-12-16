(() => {
  window.__FLOOR1__ = true;
  /* 第一层底血 180；买了「坚韧之躯」再加 20（局外解锁必须真的生效） */
  function hpMax() {
    const g = window.__g;
    return 180 + (g && g.hasUnlock && g.hasUnlock('hp') ? 20 : 0);
  }
  function begin() {
    if (!window.__g || !window.__g.player) return setTimeout(begin, 120);
    /* 不在这里 restart：启动页由 floor1.html 的 init 显示并冻结世界；
       这里只保证第一层数值和起始房，别把启动页关掉。 */
    if (!window.__g.cur || window.__g.cur.id !== 0) window.__g.enterRoom(0, 0);
    const p = window.__g.player;
    p.maxHp = hpMax(); p.hp = p.maxHp; p.grace = 1.0;
    window.__g.updateHUD();
    setTimeout(() => {
      const q = window.__g && window.__g.player;
      if (q && q.maxHp !== hpMax()) { q.maxHp = hpMax(); q.hp = q.maxHp; window.__g.updateHUD(); }
    }, 600);
    const d = document.createElement('div');
    d.id = 'floorGoal';
    d.textContent = '三层地牢 · 每层 12 间 · 打最终 BOSS';
    d.style.cssText = 'position:absolute;left:12px;top:132px;z-index:2;padding:4px 9px;border-radius:7px;background:rgba(18,11,7,.72);border:1px solid rgba(255,211,107,.28);color:#f4e4cc;font:700 12px "Microsoft YaHei",sans-serif;letter-spacing:1px;text-shadow:0 1px 2px rgba(0,0,0,.8)';
    document.getElementById('wrap').appendChild(d);
    setTimeout(() => d.remove(), 6000);
  }
  setTimeout(begin, 900);
  window.addEventListener('keydown', (e) => {
    if (e.code !== 'KeyR') return;
    setTimeout(() => {
      const q = window.__g && window.__g.player;
      if (q) { q.maxHp = hpMax(); q.hp = q.maxHp; window.__g.updateHUD(); }
    }, 90);
  });
})();
