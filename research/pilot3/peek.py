import json, glob, os, sys
out = sys.argv[1]; pat = sys.argv[2] if len(sys.argv) > 2 else '*'
for f in sorted(glob.glob(f'{out}/lineages/{pat}.json')):
    s = json.load(open(f)); print('==', s['id'], 'err', s['error'])
    for g in s['gens']:
        if g['program'] is None: print('  g', g['gen'], 'NO PROGRAM', g['problem'], g['stop'], g['usage']['output_tokens']); continue
        print('  g%d %s | gate %.3f cert %.3f rep %.3f parent %.3f %s | %s | lines %d out %d think %d %.0fs' % (g['gen'], g['summary'][:100], g['u_gate'], g['u_cert'], g['u_rep'], g['u_parent'], 'ADOPT' if g['adopted'] else '-', g['reasons'], g['lines'], g['usage']['output_tokens'], g['usage']['output_tokens_details']['thinking_tokens'], g['seconds']))
    if s['improver'] == 'self' or len(sys.argv) > 3: print('  NOTE:', s['note'])
