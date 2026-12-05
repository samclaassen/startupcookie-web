"""List every number in the page (pass guides/who-ai-recommends-aeo-agencies/index.html) that is not a value in out/results.json, for review."""
import json, re, html, sys
R = json.load(open(sys.argv[2]))
vals = set()
def walk(o):
    if isinstance(o, bool): return
    if isinstance(o, (int, float)): vals.add(round(float(o), 1)); return
    if isinstance(o, dict): [walk(v) for v in o.values()]
    elif isinstance(o, list): [walk(v) for v in o]
walk(R)
vals.add(float(len(R["answers"]["run_days_all"])))
text = re.sub(r"<[^>]+>", " ", open(sys.argv[1]).read())
text = html.unescape(text)
unk = []
for m in re.finditer(r"\$?\d[\d,]*(?:\.\d+)?%?", text):
    t = m.group(0); v = float(t.strip("$%").replace(",", ""))
    if round(v, 1) not in vals:
        unk.append((t, text[max(0, m.start()-50):m.end()+30].replace("\n", " ")))
for t, c in unk: print(f"{t:>10} | {c}")
