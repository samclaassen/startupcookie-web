"""Shared helpers for the AEO-agency study (StartupCookie, Dec 2026).

Pure standard library. Nothing here calls the network.
"""
import glob
import json
import os
import re
from urllib.parse import urlsplit, parse_qsl, urlencode

ENGINES = [
    # key in Promptwatch, short code, label used in the study
    ("claude-code-cli", "claude_code", "Claude (Claude Code, live search)"),
    ("gpt-search", "chatgpt", "ChatGPT (search)"),
    ("google-ai-overview", "google_aio", "Google AI Overviews"),
    ("claude-sonnet-4-6-20260326", "claude_chat", "Claude (chat model, search off)"),
]
ENGINE_CODE = {k: c for k, c, _ in ENGINES}
ENGINE_LABEL = {c: l for _, c, l in ENGINES}
ENGINE_ORDER = [c for _, c, _ in ENGINES]

QUESTIONS = [
    ("d48539e3-2979-4d2a-8232-0d760accce8f", "b2b_saas", "best AEO agency for B2B SaaS startups"),
    ("7a65257d-c81a-42b1-845e-783eecc6d261", "ai_startups", "best AEO agency for AI startups"),
    ("e2050814-c375-4374-a320-a5cf98932c34", "fintech", "best AEO agency for fintech startups"),
    ("4102447a-f7af-47b4-a917-72d158fd1fd9", "geo_early_stage", "who does generative engine optimization for early stage startups"),
]
QUESTION_CODE = {pid: c for pid, c, _ in QUESTIONS}
QUESTION_TEXT = {c: t for _, c, t in QUESTIONS}
QUESTION_ORDER = [c for _, c, _ in QUESTIONS]


def load_responses(raw_dir):
    """Load every responses_*.json page in raw_dir, de-duplicated by response id."""
    out = {}
    for path in sorted(glob.glob(os.path.join(raw_dir, "responses_*.json"))):
        with open(path, encoding="utf-8") as fh:
            page = json.load(fh)
        for r in page["responses"]:
            out[r["id"]] = r
    return list(out.values())


def in_window(r, start, end):
    """start and end are inclusive UTC dates, 'YYYY-MM-DD'."""
    return start <= r["createdAt"][:10] <= end


# ---------------------------------------------------------------- text cleaning
# A markdown link; the link text may hold one level of nested square brackets.
_LINK = r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(https?://[^)\s]+\)"
LINK_RE = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\((https?://[^)\s]+)\)")
# (L), (L, L), (L; L), (L and L): a parenthesised group that holds only links
CHIP_GROUP_RE = re.compile(r"\(\s*" + _LINK + r"(?:\s*(?:,|;|and)\s*" + _LINK + r")*\s*\)")
# a run of links that ends the line, with what comes directly before it
TRAILING_RUN_RE = re.compile(
    r"([.!?:][*_\"”’)]{0,2}|^)[ \t]*((?:" + _LINK + r"[ \t]*(?:,|;|and)?[ \t]*)+)[.]?[ \t]*$",
    re.M,
)
SOURCE_LABEL_RUN_RE = re.compile(
    r"\b(?:Sources?|Research references?|References?)\s*:\s*\**\s*((?:" + _LINK + r"[ \t]*(?:,|;|and)?[ \t]*)+)[.]?[ \t]*$",
    re.M | re.I,
)
SOURCES_HEAD_RE = re.compile(r"^[ \t]*(?:#+\s*)?\**\s*Sources:?\s*\**:?[ \t]*$", re.M | re.I)
BARE_DOMAIN_RE = re.compile(r"^(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/\S*)?$", re.I)


def is_citation_text(text):
    """True when link text reads as a citation, not as a name in a sentence:
    empty, a bare domain, or six or more words (a page title)."""
    t = text.strip()
    return (not t) or bool(BARE_DOMAIN_RE.match(t)) or len(t.split()) >= 6


def clean_prose(content, keep_markup=False):
    """Return the answer's own prose with source citations removed.

    Removed, in this order:
      1. Google's source chips: "Name +2 [Name +2]" and a bracketed chip that ends a line;
      2. the 'Sources' list that ends an answer (a 'Sources' line followed only by list items with links);
      3. parenthesised source chips: (link), (link, link), (link; link), (link and link);
      4. 'Source:' / 'Sources:' labels followed only by links to the end of the line;
      5. links that trail a finished sentence and run to the end of the line (citations);
         after a colon, or alone on a line, a run is removed only if it holds a
         citation-style link, so "Website: [GrowPad](...)" stays;
      6. any other link whose text is a bare domain or six or more words (a page title).
    Every remaining link is replaced by its link text, so a linked name inside a
    sentence still counts as part of the prose.
    """
    t = content.replace("\\", "")
    t = t.replace("[Highlight start]", " ").replace("[Highlight end]", " ")

    # 1. Google source chips
    t = re.sub(r"⁠[^\[\n]{1,80}\[[^\[\]\n]{1,80}\]", " ", t)
    t = re.sub(r"[ \t]*\[[^\[\]\n]{1,80}\][ \t]*$", " ", t, flags=re.M)

    # 2. trailing sources list
    for m in list(SOURCES_HEAD_RE.finditer(t))[::-1]:
        lines = [ln for ln in t[m.end():].splitlines() if ln.strip()]
        if lines and all(re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", ln) and "](" in ln for ln in lines):
            t = t[:m.start()]
            break

    # 3. parenthesised chips
    t = CHIP_GROUP_RE.sub(" ", t)

    # 4. source labels
    t = SOURCE_LABEL_RUN_RE.sub(" ", t)

    # 5. trailing citation runs
    def _trail(m):
        before, run = m.group(1), m.group(2)
        links = LINK_RE.findall(run)
        has_citation = any(is_citation_text(txt) for txt, _ in links)
        if before[:1] in (".", "!", "?"):
            return before + " "
        if has_citation:
            return before + " "
        return m.group(0)
    t = TRAILING_RUN_RE.sub(_trail, t)

    # 6. remaining citation-style links; keep the text of every other link
    t = LINK_RE.sub(lambda m: " " if is_citation_text(m.group(1)) else m.group(1), t)

    if keep_markup:
        return t
    # markdown noise that gets in the way of matching names
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"[ \t]+", " ", t)
    return t


# ---------------------------------------------------------------- URLs
TRACKING_PARAMS = {"trk", "ref", "source", "fbclid", "gclid", "srsltid", "mc_cid", "mc_eid", "igshid", "si", "feature", "t", "ab_channel", "pp"}


def normalise_url(url):
    """Normalise a cited URL so the same page is counted once.

    Lower-cased host without 'www.' or 'm.', no scheme, no fragment, no trailing
    slash, tracking parameters removed (utm_*, trk, ref, fbclid, gclid, srsltid, si,
    feature, t). YouTube keeps only the video id.
    """
    u = url.strip()
    parts = urlsplit(u if "://" in u else "https://" + u)
    host = parts.netloc.lower()
    for pre in ("www.", "m.", "amp."):
        if host.startswith(pre):
            host = host[len(pre):]
    path = re.sub(r"/+$", "", parts.path)
    q = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    if host in ("youtube.com", "youtu.be"):
        vid = None
        if host == "youtu.be":
            vid = path.strip("/")
        elif path == "/watch":
            vid = dict(parse_qsl(parts.query)).get("v")
        elif path.startswith("/shorts/"):
            return "youtube.com" + path
        if vid:
            return "youtube.com/watch?v=" + vid
    query = ("?" + urlencode(sorted(q))) if q else ""
    return host + path + query


def registrable_domain(url_or_host):
    """Host without 'www.'; sub-domains of a few shared hosts are folded to the main site."""
    host = url_or_host
    if "/" in host or "://" in host:
        host = urlsplit(host if "://" in host else "https://" + host).netloc
    host = host.lower()
    for pre in ("www.", "m.", "amp."):
        if host.startswith(pre):
            host = host[len(pre):]
    return host


# ---------------------------------------------------------------- entity dictionary
def load_entities(path):
    """Parse rules/entities.txt into a list of dicts: name, kind, patterns."""
    ents, kind = [], None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = re.match(r"^\[(\w+)\]\s*$", line.strip())
            if m:
                kind = m.group(1)
                continue
            if " = " in line:
                name, rest = line.split(" = ", 1)
                aliases = [a.strip() for a in rest.split(" | ") if a.strip()]
            else:
                name, aliases = line, []
            name = name.strip()
            pats = []
            for a in [name] + aliases:
                ci = a.startswith("~")
                a = a[1:] if ci else a
                if a.startswith("re:"):
                    pats.append(re.compile(a[3:]))
                    continue
                body = re.escape(a).replace(r"\ ", r"\s+")
                pats.append(re.compile(r"(?<![A-Za-z0-9])" + body + r"(?![A-Za-z0-9])", re.I if ci else 0))
            ents.append({"name": name, "kind": kind, "patterns": pats})
    return ents


def find_entities(prose, ents):
    """Return {name: first match start} for every entity named in the prose."""
    found = {}
    for e in ents:
        for p in e["patterns"]:
            m = p.search(prose)
            if m:
                found[e["name"]] = m.start() if e["name"] not in found else min(found[e["name"]], m.start())
    return found
