import fs from 'node:fs';
const m = JSON.parse(fs.readFileSync('manifest-sfx-samples.json', 'utf8'));
const rows = JSON.parse(fs.readFileSync('_sfx-check.json', 'utf8'));
const by = {};
for (const r of rows) by[r.file] = r;
const site = {
  swing: 'tryAttack:949 / updateEnemy:1322',
  hit: 'damageEnemy:820',
  heavy: 'damageEnemy:820',
  kill: 'killEnemy:835',
  shoot: 'tryAttack:1002 / updateEnemy:1289,1336,1363',
  arrow: 'fireCharged:1023',
  dash: 'dash:464',
  hurt: 'hurtPlayer:1045',
  pickup: 'installElement:663 / resolvePick:677 / useInteractable:796',
  coin: 'installElement:657 / installWeapon:714',
  react: 'doReaction:922 / updateEnemy:1307',
  boom: 'killEnemy:836 / updateEnemy:1269,1346,1404 / finishRun:2337',
  chime: 'installWeapon:723 / useInteractable:767,803 / update:1191 / off:1394 / advanceFloor:2321 / finishRun:2337',
  buy: 'useInteractable:790 / buyUnlock:2282',
  full: 'installElement:667 / update:1111',
  dead: 'hurtPlayer:1050',
  chest: 'useInteractable:766',
  door: 'enterRoom:599',
  boss: 'enterRoom:600',
};
let md = '| 事件键 | 变体 | 峰值 dBFS | 时长 s | 触发函数:行 | 状态 |\n|---|---|---|---|---|---|\n';
for (const k of Object.keys(m)) {
  if (k.startsWith('_')) continue;
  const files = m[k].files;
  const d = files.map(f => by[f.replace(/^sfx\//, '')]).filter(Boolean);
  const pk = d.map(x => x.peak_dbfs);
  const du = d.map(x => x.duration_s);
  md += `| \`${k}\` | ${files.length} | ${Math.min(...pk).toFixed(1)} ~ ${Math.max(...pk).toFixed(1)} | ${Math.min(...du).toFixed(2)} ~ ${Math.max(...du).toFixed(2)} | ${site[k] || '—'} | ${site[k] ? '已接' : '未接'} |\n`;
}
fs.writeFileSync('_wiring-rows.md', md);
console.log(md);
