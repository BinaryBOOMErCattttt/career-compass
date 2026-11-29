#!/usr/bin/env node
/**
 * career-compass 全量审计脚本
 * 用法：node audit.js [skill目录]
 * 默认目录：C:/DSH WORK/career-compass
 *
 * 改完任何文件后跑一次。全部 OK 才算改完。
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = process.argv[2] || require('path').dirname(__dirname);
const MIRROR = path.join(process.env.USERPROFILE, '.dsh', 'skills', 'career-compass');

const files = ['SKILL.md'].concat(
  fs.readdirSync(path.join(ROOT, 'references'))
    .filter(f => f.endsWith('.md'))
    .sort()
    .map(f => 'references/' + f)
);

const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const lines = f => read(f).split('\r\n');

let FAIL = 0;
const ok = m => console.log('  \x1b[32mOK\x1b[0m  ' + m);
const bad = m => { console.log('  \x1b[31mBAD\x1b[0m ' + m); FAIL++; };
const warn = m => console.log('  \x1b[33mWARN\x1b[0m ' + m);

console.log('\n===== career-compass 全量审计 =====');
console.log('目录: ' + ROOT);
console.log('文件: ' + files.length + ' 个\n');

// ---------- 1. 结构完整性（改文件后最容易踩的坑）----------
console.log('[1] 结构完整性');
const sk = read('SKILL.md');
const heads = sk.split('\r\n').filter(l => l.startsWith('## 第'));
if (heads.length === 0) bad('没有找到任何守则');
else {
  ok('守则 ' + heads.length + ' 条，首=' + heads[0].slice(3, 12) + ' 尾=' + heads[heads.length - 1].slice(3, 14));
  // 检查编号连续性
  const CN = { '一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10 };
  const nums = heads.map(h => {
    const m = h.match(/^## 第([一二三四五六七八九十]+)守则/);
    if (!m) return null;
    let s = m[1], v = 0;
    if (s === '十') v = 10;
    else if (s.startsWith('十')) v = 10 + (CN[s[1]] || 0);
    else if (s.length === 2 && s[1] === '十') v = (CN[s[0]] || 0) * 10;
    else if (s.length === 3) v = (CN[s[0]] || 0) * 10 + (CN[s[2]] || 0);
    else v = CN[s] || 0;
    return v;
  }).filter(x => x);
  const uniq = [...new Set(nums)];
  for (let i = 0; i < uniq.length - 1; i++) {
    if (uniq[i + 1] !== uniq[i] + 1 && uniq[i + 1] !== uniq[i]) {
      warn('守则编号跳跃: ' + uniq[i] + ' -> ' + uniq[i + 1] + '（插叙如「第一守则·五」允许）');
    }
  }
}
const critHeads = (read('references/criteria.md').match(/^## [IMS]\d/gm) || []).length;
ok('criteria 判据段: ' + critHeads);

// ---------- 2. 表格列数一致性 ----------
console.log('\n[2] 表格列数一致性');
let tblBad = 0;
for (const f of files) {
  const L = lines(f);
  let i = 0;
  while (i < L.length) {
    const t = L[i].trim();
    if (t.startsWith('|') && i + 1 < L.length && /^\|[\s\-:|]+\|$/.test(L[i + 1].trim())) {
      const cols = L[i].split('|').length;
      let j = i;
      while (j < L.length && L[j].trim().startsWith('|')) {
        if (L[j].split('|').length !== cols) {
          bad(f + ':' + (j + 1) + ' 列数 ' + L[j].split('|').length + ' vs 表头 ' + cols);
          tblBad++;
        }
        j++;
      }
      i = j;
    } else i++;
  }
}
if (!tblBad) ok('所有表格列数一致');

// ---------- 3. 四档覆盖 ----------
console.log('\n[3] 每条判据的四档覆盖');
const crit = read('references/criteria.md');
const secs = crit.split(/\r\n## /);
let noTier = 0;
for (const s of secs) {
  const name = s.split('\r\n')[0].slice(0, 22);
  if (!/^(I[1-9]|M[1-3]|S[1-7])/.test(name)) continue;
  if (!/PASS/.test(s) || !/FAIL/.test(s) || !/RISK/.test(s)) {
    bad('缺档: ' + name);
    noTier++;
  }
}
if (!noTier) ok('21 条判据 PASS/RISK/FAIL 齐全');

// ---------- 4. 待核实说明 ----------
console.log('\n[4] 「取不到证据」的处理说明');
let noWait = 0;
for (const s of secs) {
  const name = s.split('\r\n')[0].slice(0, 22);
  if (!/^(I[1-9]|M[1-3]|S[1-7])/.test(name)) continue;
  if (!s.includes('待核实')) { bad('未说明: ' + name); noWait++; }
}
if (!noWait) ok('所有判据都写了取不到证据怎么办');

// ---------- 5. 判据编号可追溯 ----------
console.log('\n[5] 判据编号可追溯');
const all = files.map(read).join('\n');
const ids = new Set((all.match(/\b(I[1-9](?:-[a-c])?|M[1-3]|S[1-7])\b/g) || []));
const missing = [];
for (const id of ids) {
  const has = crit.includes('## ' + id + ' ') || crit.includes('## ' + id + '（')
           || crit.includes('### ' + id + ' ') || crit.includes('### ' + id + '（');
  if (!has) missing.push(id);
}
if (missing.length) bad('缺定义: ' + missing.join(','));
else {
  const mainCount = (crit.match(/^## [IMS]\S*/gm) || []).length;
  ok(mainCount + ' 条主判据，' + ids.size + ' 个可引用编号（含 ' + (ids.size - mainCount) + ' 个子项）');
}

// ---------- 6. 交叉引用 ----------
console.log('\n[6] 交叉引用有效性');
let refBad = 0, refTotal = 0;
for (const f of files) {
  const txt = read(f);
  const refs = [...txt.matchAll(/见\s+`?([\w.\/]+\.md)`?\s+的「([^」]+)」/g)]
    .filter(r => !/^(xxx|XX|示例|文件名|某)/i.test(r[1]));
  for (const r of refs) {
    refTotal++;
    const target = r[1].replace(/^references\//, '');
    const tp = path.join(ROOT, 'references', target);
    if (!fs.existsSync(tp)) { bad(f + ' -> 文件缺失 ' + r[1]); refBad++; continue; }
    if (!fs.readFileSync(tp, 'utf8').includes(r[2])) {
      bad(f + ' -> 段缺失 ' + r[1] + ' 「' + r[2].slice(0, 30) + '」'); refBad++;
    }
  }
}
if (!refBad) ok(refTotal + ' 处引用全部有效');

// ---------- 7. 伪精确（判定表里的百分比阈值）----------
console.log('\n[7] 伪精确：判定表里的百分比阈值');
let pseudo = 0;
for (const f of files) {
  lines(f).forEach((l, i) => {
    const t = l.trim();
    if (!t.startsWith('|')) return;
    if (!/PASS|RISK|FAIL|待核实/.test(t)) return;
    if (/禁止|反例|已废止|原来|历史|教训|❌|案例|实测|\[R\d+\]/.test(t)) return;
    const cells = t.split('|').map(x => x.trim()).filter(x => x);
    const judge = cells.find(c => /PASS|RISK|FAIL|待核实/.test(c)) || '';
    const thr = cells.find(c => /^≥?\s*\d+(\.\d+)?\s*%/.test(c)) || '';
    if (thr) { bad(f + ':' + (i + 1) + ' 阈值「' + thr.slice(0, 30) + '」'); pseudo++; }
  });
}
if (!pseudo) ok('没有拍出来的百分比阈值');

// ---------- 8. 补丁史残留 ----------
console.log('\n[8] 补丁史残留（应为 0，统一用 [Rn] 角标）');
let hist = 0;
for (const f of files) {
  const c = (read(f).match(/第 \d+ 轮(补|修|重写|新增|验证)/g) || []).length;
  if (c) { bad(f + ' 有 ' + c + ' 处未压缩'); hist += c; }
}
if (!hist) ok('全部压缩为 [Rn] 角标');

// ---------- 9. 术语混用 ----------
console.log('\n[9] 术语混用（ASCII 箭头）');
let mix = 0;
for (const f of files) {
  if (f.includes('maintainer')) continue; // 历史记录允许
  const c = (read(f).match(/RISK->/g) || []).length;
  if (c) { bad(f + ' 有 ' + c + ' 处 RISK->'); mix += c; }
}
if (!mix) ok('统一使用 RISK→');

// ---------- 10. 换行符 ----------
console.log('\n[10] 换行符一致性');
let crlf = 0;
for (const f of files) {
  const b = fs.readFileSync(path.join(ROOT, f)).toString('binary');
  const c = (b.match(/\r\n/g) || []).length, l = (b.match(/\n/g) || []).length;
  if (c !== l) { bad(f + ' CRLF=' + c + ' LF=' + l); crlf++; }
}
if (!crlf) ok('全部 CRLF');

// ---------- 11. 空章节 ----------
console.log('\n[11] 空章节（标题后连续两个空行）');
let empty = 0;
for (const f of files) {
  const L = lines(f);
  L.forEach((l, i) => {
    if (/^#{2,4} /.test(l) && (L[i + 1] || '').trim() === '' && (L[i + 2] || '').trim() === '') {
      bad(f + ':' + (i + 1) + ' ' + l.slice(0, 40)); empty++;
    }
  });
}
if (!empty) ok('没有空章节');

// ---------- 12. 副本一致性 ----------
console.log('\n[12] 镜像副本一致性');
let mirrorBad = 0;
for (const f of files) {
  const src = path.join(ROOT, f);
  const dst = path.join(MIRROR, f);
  if (!fs.existsSync(dst)) { bad(f + ' 镜像缺失'); mirrorBad++; continue; }
  const a = crypto.createHash('md5').update(fs.readFileSync(src)).digest('hex');
  const b = crypto.createHash('md5').update(fs.readFileSync(dst)).digest('hex');
  if (a !== b) { bad(f + ' 不一致'); mirrorBad++; }
}
if (!mirrorBad) ok(files.length + ' 个文件全部一致');

// ---------- 汇总 ----------
console.log('\n===== 结果 =====');
if (FAIL === 0) {
  console.log('\x1b[32m全部通过（0 个问题）\x1b[0m');
  console.log('\n注意：这只证明结构完整，不证明判定正确。');
  console.log('判定正确性必须跑真实案例——见 maintainer.md 铁律二。');
  process.exit(0);
} else {
  console.log('\x1b[31m发现 ' + FAIL + ' 个问题\x1b[0m');
  process.exit(1);
}

for (const id of ids) {
  const has = crit.includes('## ' + id + ' ') || crit.includes('## ' + id + '（')
           || crit.includes('### ' + id + ' ') || crit.includes('### ' + id + '（');
  if (!has) missing.push(id);
}