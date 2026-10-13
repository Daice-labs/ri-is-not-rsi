"""Post hoc description (written 2026-10-10, after all runs): where do the lemma programs stored inside the winning
improvers come from? For every lineage whose final improver beats the seed, every string literal of the final improver
that defines transform() and has at least 15 non-trivial lines is traced to the first rewrite call of that lineage whose
reply contains at least 90% of its lines; reported is the share of those lines that were already in the prompt of that
call (the prompt holds the current improver and the evaluation report with programs returned in training runs), the share
that occurs in a reply of the small model logged before that call, and the share that was in the improver being rewritten. Also counts rounds made by an already rewritten improver.
Usage: python3 posthoc_origin.py  ->  results_confirm/posthoc_origin.json"""
import json, glob, os, re
norm = lambda l: re.sub(r'\s+', ' ', l.strip())
SEED = None
def earliest_small(d, wanted, before):
    """Lines of `wanted` that occur in a reply of the small model logged before time `before`."""
    found = set()
    with open(d + '/calls.jsonl') as f:
        for line in f:
            if '"claude-haiku-5-5"' not in line: continue
            r = json.loads(line)
            if r['time'] >= before: continue
            for x in r['reply'].split('\n'):
                x = norm(x)
                if x in wanted: found.add(x)
    return found
OUT = {}
for d, name in (('results_rsi', 'first_run'), ('results_confirm', 'confirmation')):
    S = json.load(open('results_confirm/summary_confirm.json'))[name]
    winners = [int(l['id'].rsplit('-', 1)[1]) for l in S['lineages'] if l['beats_seed']]
    opus = []
    with open(d + '/calls.jsonl') as f:
        for line in f:
            if '"claude-opus-5"' in line:
                r = json.loads(line)
                if r['tag'].startswith('two-cert-') and '/round' in r['tag']: opus.append(r)
    res = {}; later_rounds = later_adopted = lineages_later = 0
    for f in sorted(glob.glob(d + '/lineages/two-cert-*.json')):
        if f.endswith('.R.json'): continue
        L = json.load(open(f)); k = int(L['id'].rsplit('-', 1)[1])
        if name == 'first_run' and k > 6: continue
        seed = L['rounds'][0]['start']
        lr = [rd for rd in L['rounds'] if rd['start'] != seed]
        later_rounds += len(lr); later_adopted += sum(rd['adopted'] for rd in lr); lineages_later += bool(lr)
        if k not in winners: continue
        src = open(f"{d}/improvers/{L['improver']}.py").read()
        blocks = [m.group(2) for m in re.finditer(r"(r?'''|r?\"\"\")(.*?)(?:'''|\"\"\")", src, re.S) if 'def transform' in m.group(2)]
        out = []
        for b in blocks:
            lines = [norm(l) for l in b.split('\n') if len(l.strip()) > 25]
            if len(lines) < 15: continue
            for r in sorted((r for r in opus if r['tag'].startswith(f'two-cert-{k}/')), key=lambda r: r['time']):
                rn = {norm(x) for x in r['reply'].split('\n')}
                if sum(l in rn for l in lines) / len(lines) >= 0.9:
                    pn = {norm(x) for x in r['prompt'].split('\n')}
                    rnd = int(re.search(r'round(\d)', r['tag']).group(1)); start = L['rounds'][rnd - 1]['start']
                    sn = {norm(x) for x in open(f"{d}/improvers/{start}.py").read().split('\n')}
                    early = earliest_small(d, set(lines), r['time'])
                    out.append(dict(lines=len(lines), first_call=r['tag'], in_prompt=round(sum(l in pn for l in lines) / len(lines), 3),
                                    in_earlier_reply_of_small_model=round(sum(l in early for l in lines) / len(lines), 3),
                                    in_prompt_and_earlier_small_reply=round(sum(l in early and l in pn for l in lines) / len(lines), 3),
                                    in_improver_being_rewritten=round(sum(l in sn for l in lines) / len(lines), 3), rewritten_improver_is_seed=start == seed))
                    break
            else: out.append(dict(lines=len(lines), first_call=None))
        res[L['id']] = dict(first_line=src.split('\n')[0][:200], stored_programs=out)
    OUT[name] = dict(winners=res, rounds_made_by_a_rewritten_improver=later_rounds, of_which_adopted=later_adopted, lineages_with_such_rounds=lineages_later)
json.dump(OUT, open('results_confirm/posthoc_origin.json', 'w'), indent=1)
print(json.dumps(OUT, indent=1))
