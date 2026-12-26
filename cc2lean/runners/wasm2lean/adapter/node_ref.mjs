// Reference: one fresh V8 instance per frozen call. node node_ref.mjs module.wasm export cases.txt
import fs from 'node:fs';
const [, , file, name, cases] = process.argv;
const mod = new WebAssembly.Module(fs.readFileSync(file));
if (WebAssembly.Module.imports(mod).length) { console.log('imports'); process.exit(1); }
const hex = (u, a, b) => Buffer.from(u.buffer, u.byteOffset + a, b - a).toString('hex');
const out = [];
for (const l of fs.readFileSync(cases, 'utf8').split('\n').filter(x => x)) {
  const [args, addr, data] = l.split('|'); const inst = new WebAssembly.Instance(mod, {});
  const m = inst.exports.memory; const start = Buffer.from(data, 'hex');
  new Uint8Array(m.buffer).set(start, Number(addr)); const before = new Uint8Array(m.buffer).slice();
  const av = args.split(' ').filter(x => x).map(x => { const [t, v] = x.split(':'); return t === 'i64' ? BigInt.asIntN(64, BigInt(v)) : Number(v) | 0; });
  let r;
  try { const v = inst.exports[name](...av); r = 'ok ' + (v === undefined ? '' : typeof v === 'bigint' ? 'i64:' + BigInt.asUintN(64, v) : 'i32:' + (v >>> 0)); }
  catch (e) { r = e instanceof WebAssembly.RuntimeError ? 'trap ' : 'error ' + String(e).replace(/[\n|]/g, ' '); }
  const after = new Uint8Array(m.buffer); const d = []; let i = 0;
  while (i < after.length) { if (after[i] === (i < before.length ? before[i] : 0)) { i++; continue; }
    let j = i; while (j < after.length && after[j] !== (j < before.length ? before[j] : 0)) j++; d.push(i + ':' + hex(after, i, j)); i = j; }
  out.push(r + '|' + after.length + '|' + d.join(' '));
}
console.log(out.join('\n'));
