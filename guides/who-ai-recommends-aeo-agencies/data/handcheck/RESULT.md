# Hand check, Dec 5, 2026

Sample: 20 answers, 5 per engine, drawn with `random.seed(20261205)` from the 278 answers in the
window (ids in `sample_ids.txt`). For each answer I read the answer's own prose (citations
stripped by `aeo_lib.clean_prose`) and compared it with the script's output: agencies named,
agencies mentioned only as a source credit, the self-ranking warning, dollar amounts, and
StartupCookie.

Separately, I read every answer the warning rule flagged on ChatGPT, Google AI Overviews and
Claude without search (12), every Claude (live search) answer it missed (5 on the first pass),
and every Google answer containing "themselves", "self-", "own list", "agency-written" or
"vendor" (16, none a warning).

## What the check found, and the fixes

1. **Dollar amounts that were not prices.** Answer 1 (0ba3aacc) counted "$5M–$50M ARR" and
   "$1M" as prices. Fix: amounts of $1M or more, and amounts followed by ARR, MRR, revenue,
   funding, raised, valuation or pipeline, are no longer counted.
2. **"such as" treated as a source credit.** Answer 11 (42870fa5) names "Agencies (such as
   Percepture or daydream)"; the script had counted Percepture as a source credit. Fix:
   removed "such as" from the credit rule.
3. **Lower-case name.** The same answer writes "daydream" in lower case. Fix: added the alias.
4. **Warning rule, first pass.** It missed five Claude (live search) answers that say
   "agency-written listicles", "vendor-written 'best of' lists", "agencies' own 'best of'
   lists" and "written by the agencies they rank first" after an earlier "published". It
   also flagged five ChatGPT sentences about case-study figures or pricing sources, not about
   who wrote the rankings. Fix: self-contained phrases ("agency-written lists") count on
   their own; other claims count only when a list word starts before the claim ends; "are"
   and "is" are no longer claim verbs; "agency-published" needs a list word after it.
   After the fix all 69 Claude (live search) answers match, and the 12 flagged answers on
   the other engines are all real warnings.
5. **Agency names.** In all 20 answers every agency in a list item or heading was matched.
   One judgement call is left as is: answer 16 (cb31e8c1, Claude without search) says "Sage
   and Graphite"; "Sage" alone is not counted as First Page Sage.

After the fixes the script's output agrees with my reading on all 20 answers
(`sample_after_fixes.txt`).

## Not a StartupCookie mention

Promptwatch's own `mentionedOurBrand` flag marks one answer (82f5709a, Claude without search,
Nov 19). Its text does not contain "StartupCookie" or "Startup Cookie", and it cites nothing,
so the study counts 0.

## Later fixes, found while writing the page (Dec 5)

- A homepage is never a list page (Promptwatch had marked discoveredlabs.com's homepage as a
  listicle).
- A dollar amount followed by "a year" before "per month" is not monthly.
