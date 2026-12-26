"""Join the measurements into the scorecard row."""
import collections, json, subprocess as sp
from common import *
J = lambda n: json.loads((RV / n).read_text()); imp, agree, full, forms, con, why = (J(x + '.json') for x in ('import-state', 'agree', 'import-full', 'forms', 'contradicted', 'causes'))
commit = sp.check_output(['git', '-C', TOOL, 'rev-parse', 'HEAD'], text=True).strip(); assert not sp.check_output(['git', '-C', TOOL, 'status', '--porcelain', '--untracked-files=no'], text=True)
def refused(i):
    r = why[i].get('reached', {}); s = imp[i]['why'].split('rv2lean: ')[-1]
    if r.get('indirect call') or r.get('indirect jump'): k = 'indirect call or jump in reached code (RV32IMC import takes direct calls only)'
    elif r.get('tail call by auipc and jalr'): k = 'direct tail call by AUIPC/JALR through t1 is taken for an indirect jump'
    else: k = 'the dense span holds unreached code that the importer refuses (trap instruction or call out of the span)'
    return f'import refused, {k}: {s}'
def summary(i):
    p = TOOL / f'Cohort/F{i}.json'
    if full[i]['ok']: return {'whole state only': 'no summary, only the state theorem', 'guarded structured + whole state': 'only a guarded summary (no termination proof)'}.get(
        json.loads(p.read_text())['certificate'], json.loads(p.read_text())['certificate'].split(' + ')[0] + ' summary for return address 0, which is not the contract')
    return 'none, the generator fails at Lean ' + (full[i]['why'] if ' limit of ' in full[i]['why'] else 'recursion limit' if 'maximum recursion' in full[i]['why'] else 'rejects its proof')
F = {}; S = collections.Counter(); K = collections.Counter()
for f in FUNCS:
    i = f['id']; a = agree.get(i, {}); ok = imp[i]['ok'] and bool(a.get('imported_bytes')); x = {'import': ok, 'agree': a.get('agree', 0) if ok else 0, 'admitted': 0, 'cause': ''}
    if con.get(i, {}).get('contradicted'): x['label'] = 'contradicted'; x['cause'] = 'the original code breaks its documentation on an intended input, confirmed in Unicorn on the final file' + ('' if ok else '; ' + refused(i))
    elif not ok: x['label'] = 'unsupported'; x['cause'] = refused(i)
    else: x['label'] = 'inconclusive'; x['cause'] = f"the property command can't state this contract (one scalar relation of a0 to a0-a2 or a constant); summary: {summary(i)}"; S[summary(i)] += 1
    if not ok: K[refused(i).split(': ')[0]] += 1
    F[i] = x
out = {'scorecard': 1, 'tool': 'RV2Lean', 'profile': 'RV32IMC', 'side': 'development', 'commit': commit, 'command': 'sh rv/adapter/run.sh',
       'evidence': f'https://github.com/ANRGUSC/rv2lean/tree/{commit}', 'forms': {k: forms[k] for k in ('total', 'modelled', 'validated')}, 'functions': F}
(RV / 'rv2lean-rv32imc-dev.json').write_text(json.dumps(out, indent=1) + '\n')
print('import', sum(x['import'] for x in F.values()), 'agree', sum(x['agree'] == 200 for x in F.values()), collections.Counter(x['label'] for x in F.values())); print(dict(K)); print(dict(S))
