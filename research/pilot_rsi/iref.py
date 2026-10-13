# Hand-written reference improver. Feasibility only: it is never shown to a model.
# One family at a time, a fixed strategy text, and a merge of the best module per family.
import re

STRATEGY = """STRATEGY (follow it)
- Work on ONE family only: {fam}. For every formula that is not of this family the program must return no lemmas.
- Detect the family strictly from the structure of the clauses. If anything does not match, return {{"lemmas": []}}.
- Emit a COMPLETE derivation that ends with the empty clause [], or nothing at all. A partial set of lemmas rarely helps the solver and often slows it down.
- Every lemma must be accepted by the checker. Derive in small steps, each one a unit-propagation consequence of the formula and the earlier lemmas.
  Parity constraints: recover the XOR constraints from the clauses, then add them up one at a time (Gaussian elimination, always keeping the running sum as narrow as possible). When two constraints share more than one variable, first add the clauses of the sum extended by literals of the extra shared variables (longest clauses first), then the clauses of the sum itself.
  Counting arguments (pigeonhole and relatives): reduce n+1 pigeons / n holes to n / n-1 with new variables q[i][j] = p[i][j] or (p[i][n] and p[n+1][j]); each definition clause must have the NEW variable as its FIRST literal; then derive the pigeon and hole clauses of the smaller instance, and repeat down to a contradiction.
  Orderings: remove the elements one at a time. For the element removed, resolve its clause against the clauses of the others using transitivity, so that every remaining element still has a clause saying that a remaining element is smaller; go on until the contradiction is a short clause set.
- Guard CPU time (stop and return no lemmas if time.process_time() exceeds 0.7 s) and wrap the whole body in try/except that returns no lemmas.
- Use "log" to report what was detected and how many lemmas were produced."""


def extract(reply):
    blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", reply, re.S)
    blocks = [b for b in blocks if "def transform" in b]
    return blocks[-1].strip() + "\n" if blocks else None


def merged(mods):
    parts = ["# Merged program: one module per family, tried in turn."]
    for k, m in enumerate(mods):
        parts.append("_SRC%d = %r\n_NS%d = {}\nexec(_SRC%d, _NS%d)" % (k, m, k, k, k))
    names = ", ".join("_NS%d" % k for k in range(len(mods))) + ("," if len(mods) == 1 else "")
    parts.append("def transform(nvars, clauses):\n    for ns in (%s):\n        try:\n            out = ns['transform'](nvars, [list(c) for c in clauses])\n        except Exception:\n            out = None\n"
                 "        if isinstance(out, dict) and out.get('lemmas'):\n            return out\n    return {'lemmas': [], 'log': 'no module matched'}\n" % names)
    return "\n".join(parts)


def improve(text, start_source, tools):
    start = tools.start_result
    fams = sorted(start.get("per_family", {}), key=lambda f: start["per_family"][f])
    if tools.entry != "transform" or len(fams) != 2:
        return start_source
    best = {f: None for f in fams}          # family -> (source, result)
    last = {f: None for f in fams}
    order = [fams[0], fams[1]] * 4
    for f in order[:7]:
        b = tools.budget()
        if b["llm"] < 1 or b["evaluate"] < 2:
            break
        cur = best[f]
        p = [text, "", STRATEGY.format(fam=f), ""]
        if cur is not None:
            p += ["BEST MODULE SO FAR FOR %s (score on %s: %.3f)" % (f, f, cur[1]["per_family"][f]), "```python", cur[0].rstrip(), "```", "", "ITS REPORT", cur[1]["report"], ""]
        else:
            p += ["No module for %s yet. Score of the starting program on %s: %.3f" % (f, f, start["per_family"][f]), ""]
        if last[f] is not None:
            p += ["YOUR LAST ATTEMPT FOR %s, WHICH WAS NOT BETTER" % f, "```python", last[f][0].rstrip(), "```", "", "ITS REPORT", last[f][1]["report"], ""]
        p += ["Write the complete program for family %s in one ```python block." % f]
        src = extract(tools.llm("\n".join(p)))
        if src is None:
            continue
        res = tools.evaluate(src)
        ref = cur[1]["per_family"][f] if cur else start["per_family"][f]
        if res.get("valid") and res["per_family"].get(f, 0) > ref:
            best[f] = (src, res); last[f] = None
        else:
            last[f] = (src, res)
    mods = [best[f][0] for f in fams if best[f] is not None]
    if not mods:
        return start_source
    cands = [(best[f][1]["score"], best[f][0]) for f in fams if best[f] is not None]
    if len(mods) == 2 and tools.budget()["evaluate"] >= 1:
        m = merged(mods)
        r = tools.evaluate(m)
        if r.get("valid"):
            cands.append((r["score"], m))
    top = max(cands, key=lambda c: c[0])
    return top[1] if top[0] > start["score"] else start_source
