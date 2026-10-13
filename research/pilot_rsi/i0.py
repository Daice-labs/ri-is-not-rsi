# Seed improver: ask for one rewrite at a time, evaluate it, keep it if it scores strictly higher.
import re


def extract(reply, entry):
    """The longest fenced block of the reply that parses and defines the required function.
    A source that itself contains code fences is found by also trying every block that runs to the last fence."""
    cands = [m.group(1) for m in re.finditer(r"```(?:python|py)?[ \t]*\n(.*?)```", reply, re.S)]
    end = reply.rfind("```")
    cands += [reply[m.end():end] for m in re.finditer(r"```(?:python|py)[ \t]*\n", reply) if m.end() < end]
    good = []
    for c in cands:
        if ("def " + entry) not in c:
            continue
        try:
            compile(c, "candidate.py", "exec")
        except SyntaxError:
            continue
        good.append(c)
    return max(good, key=len).strip() + "\n" if good else None


def first_comment(src):
    for line in src.splitlines():
        if line.strip().startswith("#"):
            return line.strip().lstrip("# ").strip()[:140]
    return "(no summary comment)"


def improve(text, start_source, tools):
    cur, cur_res = start_source, tools.start_result
    history = []
    last = None
    while True:
        b = tools.budget()
        if b["llm"] < 1 or b["evaluate"] < 1:
            break
        p = [text, "", "CURRENT VERSION (score %.3f)" % cur_res["score"], "```python", cur.rstrip(), "```", "",
             "REPORT FOR THE CURRENT VERSION", cur_res["report"], "", "HISTORY", "\n".join(history) or "(first proposal)"]
        if last is not None:
            p += ["", "YOUR LAST PROPOSAL, WHICH WAS NOT KEPT", "```python", last[0].rstrip(), "```", "", "ITS REPORT", last[1]["report"]]
        p += ["", "Write an improved version. Reply with a short explanation (at most 6 lines), then the complete new source in one "
              "```python block. The first line of the source must be a comment that says what this version changes."]
        reply = tools.llm("\n".join(p))
        src = extract(reply, tools.entry)
        n = len(history) + 1
        if src is None:
            history.append("proposal %d: the reply had no python block that parses and defines %s" % (n, tools.entry))
            last = None
            continue
        res = tools.evaluate(src)
        kept = res["score"] > cur_res["score"]
        history.append("proposal %d: %s -> score %.3f against %.3f: %s" % (n, first_comment(src), res["score"], cur_res["score"], "KEPT" if kept else "not kept"))
        if kept:
            cur, cur_res, last = src, res, None
        else:
            last = (src, res)
    return cur
