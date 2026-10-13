"""Trusted wrapper, run inside the jail: python3 -I iwrapper.py
Reads one JSON line (improver source, text, start source, start result, entry) from stdin, runs improve(), and talks to
the harness over stdin/stdout, one JSON object per line. The improver's own prints go to stderr."""
import sys, json, os, traceback
_in = sys.stdin; _out = os.fdopen(os.dup(1), 'w'); sys.stdout = sys.stderr


def _rpc(req):
    _out.write(json.dumps(req) + '\n'); _out.flush()
    line = _in.readline()
    if not line: raise RuntimeError('harness closed the connection')
    r = json.loads(line)
    if not r.get('ok'): raise RuntimeError('request refused: ' + str(r.get('error')))
    return r


class Tools:
    def __init__(self, init): self.entry = init['entry']; self.start_result = init['start_result']
    def llm(self, prompt): return self.llm_many([prompt])[0]
    def llm_many(self, prompts): return _rpc({'op': 'llm', 'prompts': [str(p) for p in prompts]})['results']
    def evaluate(self, source): return self.evaluate_many([source])[0]
    def evaluate_many(self, sources): return _rpc({'op': 'evaluate', 'sources': [str(s) for s in sources]})['results']
    def budget(self): return _rpc({'op': 'budget'})['budget']


init = json.loads(_in.readline())
try:
    ns = {'__name__': 'improver'}
    exec(compile(init['improver'], 'improver.py', 'exec'), ns)
    out = ns['improve'](init['text'], init['start_source'], Tools(init))
    if not isinstance(out, str): raise TypeError('improve must return a str, got ' + type(out).__name__)
    _out.write(json.dumps({'op': 'return', 'source': out}) + '\n')
except BaseException:
    _out.write(json.dumps({'op': 'fail', 'error': traceback.format_exc()[-1500:]}) + '\n')
_out.flush()
