#!/usr/bin/env python3
"""Follow-up count for the AEO-agency study: Dec 5 to Dec 10, 2026.

Same questions, engines and StartupCookie matching rule as analyze.py, on a later pull.
Only StartupCookie's own result is counted here; the agency tables are not re-run.

    python3 -I update_dec10.py      # standard library only, no network

Writes out/update-2026-12-10.json and out/update-2026-12-10.md.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aeo_lib as L  # noqa: E402

WINDOW = ("2026-12-05", "2026-12-10")  # inclusive UTC dates of the answer's createdAt
RESP_DIR = os.path.join(HERE, "raw", "pull-2026-12-10T2320Z")
OUT = os.path.join(HERE, "out")
SC_NAME_RE = re.compile(r"startup\s?cookie", re.I)  # same rule as analyze.py
SC_DOMAIN = "startupcookie.com"


def main():
    resp = [r for r in L.load_responses(RESP_DIR) if L.in_window(r, *WINDOW)]
    resp.sort(key=lambda r: (r["createdAt"], r["model"], r["prompt"]["id"]))
    rows = []
    for r in resp:
        prose = L.clean_prose(r["content"])
        cits = r.get("citations") or []
        sc_urls = sorted(set(L.normalise_url(c["url"]) for c in cits if L.registrable_domain(c["url"]) == SC_DOMAIN))
        rows.append({
            "id": r["id"], "date": r["createdAt"][:10],
            "engine": L.ENGINE_CODE[r["model"]], "question": L.QUESTION_CODE[r["prompt"]["id"]],
            "sc_named": bool(SC_NAME_RE.search(prose)),
            "sc_in_raw_text": bool(SC_NAME_RE.search(r["content"])),
            "sc_cited": bool(sc_urls), "sc_urls": sc_urls,
            "pw_mentioned_our_brand": bool(r.get("mentionedOurBrand")),
        })

    def tally(sel):
        return {"answers": len(sel), "named": sum(x["sc_named"] for x in sel), "cited": sum(x["sc_cited"] for x in sel)}

    R = {
        "window": {"start": WINDOW[0], "end": WINDOW[1], "basis": "UTC date of each answer's createdAt"},
        "pulled": "2026-12-10T23:20Z",
        "run_days": sorted(set(x["date"] for x in rows)),
        "all": tally(rows),
        "by_engine": {c: tally([x for x in rows if x["engine"] == c]) for c in L.ENGINE_ORDER},
        "by_question": {q: tally([x for x in rows if x["question"] == q]) for q in L.QUESTION_ORDER},
        "named_or_cited_answers": [x for x in rows if x["sc_named"] or x["sc_cited"] or x["sc_in_raw_text"]],
        "promptwatch_flag_disagreements": [x["id"] for x in rows if x["pw_mentioned_our_brand"] != x["sc_named"]],
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "update-2026-12-10.json"), "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1)
    o = ["# Follow-up: Dec 5 to Dec 10, 2026\n",
         "Answers: %d. Run days: %s.\n" % (R["all"]["answers"], ", ".join(R["run_days"])),
         "| Engine | Answers | Name StartupCookie | Cite startupcookie.com |", "|---|---|---|---|"]
    for c in L.ENGINE_ORDER:
        x = R["by_engine"][c]
        o.append("| %s | %d | %d | %d |" % (L.ENGINE_LABEL[c], x["answers"], x["named"], x["cited"]))
    o.append("| All | %d | %d | %d |" % (R["all"]["answers"], R["all"]["named"], R["all"]["cited"]))
    o += ["", "| Question | Answers | Name StartupCookie | Cite startupcookie.com |", "|---|---|---|---|"]
    for q in L.QUESTION_ORDER:
        x = R["by_question"][q]
        o.append("| %s | %d | %d | %d |" % (L.QUESTION_TEXT[q], x["answers"], x["named"], x["cited"]))
    o += ["", "Answers that name or cite StartupCookie:"]
    for x in R["named_or_cited_answers"]:
        o.append("- %s, %s, %s: named=%s, cited=%s %s (response %s)" % (
            x["date"], L.ENGINE_LABEL[x["engine"]], L.QUESTION_TEXT[x["question"]], x["sc_named"], x["sc_cited"], x["sc_urls"], x["id"]))
    with open(os.path.join(OUT, "update-2026-12-10.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main()
