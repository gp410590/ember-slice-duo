# -*- coding: utf-8 -*-
"""从 manifest-sfx-samples.json 生成一张试听页（每行事件 + 逐条播放按钮）。

用法: python make_audition.py
输出: <audio_dir>/_audition.html

注意: 不要把 <audio> 放进 <table> 里（浏览器表格解析会把它们挪出 <tr>，
      document/row 查询都会落空 → 点了没反应）。这里按钮只带 data-src，JS 用 new Audio() 播。
"""
import json
import os
import html

AUDIO = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(AUDIO, 'manifest-sfx-samples.json')
OUT = os.path.join(AUDIO, '_audition.html')

LABEL = {
    'swing': '近战挥砍', 'hit': '轻受击', 'heavy': '重受击', 'kill': '怪死',
    'shoot': '枪击', 'arrow': '放箭', 'dash': '冲刺', 'hurt': '玩家挨打',
    'pickup': '捡东西', 'coin': '金币/购买', 'react': '元素命中', 'boom': '反应爆炸',
    'chime': '提示/解锁', 'buy': '商店买', 'full': '槽满提示', 'dead': '玩家死亡',
    'chest': '开宝箱', 'door': '过房间门', 'boss': 'BOSS 吼',
}


def main():
    with open(MAN, encoding='utf-8') as f:
        m = json.load(f)
    rows = []
    for k, v in m.items():
        if k == '_meta' or not isinstance(v, dict):
            continue
        files = v.get('files') or []
        if not files:
            continue
        cells = ''.join(
            '<button class="p" data-src="%s">%d</button>' % (html.escape(f), i)
            for i, f in enumerate(files, 1)
        )
        rows.append(
            '<tr><td class="k">%s</td><td class="l">%s</td><td class="b">%s</td>'
            '<td class="n">%d 条</td></tr>'
            % (html.escape(k), html.escape(LABEL.get(k, '')), cells, len(files))
        )
    body = '''
<!doctype html><meta charset="utf-8"><title>元素地牢 · SFX 试听</title>
<meta http-equiv='cache-control' content='no-store'>
<style>
 :root { color-scheme: dark; }
 body { background:#141020; color:#e8e2f5; font:14px/1.6 "Microsoft YaHei",system-ui,sans-serif; margin:0; padding:26px 30px 60px; }
 h1 { font-size:19px; margin:0 0 4px; }
 .hint { color:#8f86a8; margin:0 0 8px; }
 #log { color:#ffd36b; min-height:1.4em; margin:0 0 14px; font-size:13px; }
 table { border-collapse:collapse; width:100%; max-width:900px; }
 td { border-bottom:1px solid #241d38; padding:8px 10px; vertical-align:middle; }
 .k { color:#ffd36b; font-family:Consolas,monospace; width:130px; }
 .l { color:#cfc6e6; width:120px; }
 .n { color:#6f6787; font-size:12px; text-align:right; }
 button.p { background:#2a2240; color:#e8e2f5; border:1px solid #463a68; border-radius:7px;
            padding:4px 13px; margin-right:6px; cursor:pointer; font-size:13px; }
 button.p:hover { background:#3a2f58; }
 button.p.on { background:#6b4fd8; border-color:#8f78ff; }
</style>
<h1>元素地牢 · 音效试听（Mixkit 采样版）</h1>
<p class="hint">点数字按钮逐条听。哪条不像，告诉我「事件键 + 第几条」（例如 hit 第 1 条），我换源或换风格。全部免费商用、无需署名。</p>
<p class="hint"><b>别双击文件打开</b>，要走 http://127.0.0.1:8899/art/audio/_audition.html （file:// 下浏览器会拦音频）。</p>
<p><button id="playall">▶ 依次播放全部</button> <button id="stopall">■ 停</button></p>
<p id="log">等待点击…</p>
<table>__ROWS__</table>
<script>
 const cache = new Map();
 const log = document.getElementById('log');
 function getAudio(src) {
   if (!cache.has(src)) {
     const a = new Audio(src);
     a.preload = 'auto';
     a.addEventListener('error', () => { log.textContent = '加载失败: ' + src; });
     cache.set(src, a);
   }
   return cache.get(src);
 }
 let queue = [], playing = false;
 function playNext() {
   if (!queue.length) { playing = false; log.textContent = '全部播完'; return; }
   const item = queue.shift();
   const a = getAudio(item.src);
   a.currentTime = 0;
   log.textContent = '▶ ' + item.key + ' / ' + item.src;
   const p = a.play();
   if (p && p.then) p.catch(err => { log.textContent = '播放被拒: ' + err.name + ' → ' + item.src; playNext(); });
   a.onended = () => { if (playing) setTimeout(playNext, 120); };
 }
 document.getElementById('playall').addEventListener('click', () => {
   cache.forEach(a => { a.pause(); a.currentTime = 0; });
   queue = Array.from(document.querySelectorAll('button.p')).map(b => ({ key: b.closest('tr').querySelector('.k').textContent, src: b.dataset.src }));
   playing = true;
   playNext();
 });
 document.getElementById('stopall').addEventListener('click', () => {
   playing = false; queue = [];
   cache.forEach(a => { a.pause(); a.currentTime = 0; });
   log.textContent = '已停';
 });
 document.addEventListener('click', (ev) => {
   const b = ev.target.closest('button.p');
   if (!b) return;
   playing = false; queue = [];
   const src = b.dataset.src;
   if (!src) { log.textContent = '按钮上没有 data-src'; return; }
   cache.forEach((a, s) => { if (s !== src) { a.pause(); a.currentTime = 0; } });
   const a = getAudio(src);
   window.__lastAudio = a;   // 自测钩子：外部脚本可读播放状态
   try { a.currentTime = 0; } catch (e) {}
   const p = a.play();
   if (p && p.then) {
     p.then(() => { log.textContent = '▶ ' + src; })
      .catch(err => { log.textContent = '播放被拒: ' + err.name + ' / ' + err.message + ' → ' + src; });
   } else {
     log.textContent = '▶ ' + src;
   }
   b.closest('tr').querySelectorAll('button.p').forEach(x => x.classList.remove('on'));
   b.classList.add('on');
 });
</script>
'''.replace('__ROWS__', ''.join(rows))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(body)
    print('wrote', OUT, 'rows=', len(rows))


if __name__ == '__main__':
    main()
