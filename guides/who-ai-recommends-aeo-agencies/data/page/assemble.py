"""Assemble guides/who-ai-recommends-aeo-agencies/index.html from the shared parts of an existing guide."""
import json, re, sys
repo, body_path = sys.argv[1], sys.argv[2]
src = open(f"{repo}/guides/aeo-for-b2b-saas/index.html", encoding="utf-8").read()
body = open(body_path, encoding="utf-8").read()
URL = "https://startupcookie.com/guides/who-ai-recommends-aeo-agencies/"
TITLE = "Who AI Recommends as an AEO Agency | StartupCookie"
H1 = "Who AI Recommends When You Ask for an AEO Agency"
DESC = "We tracked 278 answers from ChatGPT, Claude and Google AI Overviews to four AEO-agency questions: which agencies they name, what they cite and what they warn."
assert len(TITLE) <= 60, len(TITLE)
assert 140 <= len(DESC) <= 160, len(DESC)
PUB = "2026-12-04T09:00:00-08:00"

head_end = src.index("<!-- Site-wide Organization schema")
styles_start = src.index("<!-- Fonts + Tailwind")
nav_start = src.index("<!-- Navigation (shared")
art_start = src.index("<!-- Article container -->")
footer_start = src.index("<!-- Footer (shared")
ld_start = src.index("<!-- JSON-LD schema blocks.")
tail_start = src.index('<script src="/site-config.js">')

head = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{TITLE}</title>
  <link rel="icon" href="/assets/cookie-hero.svg" type="image/svg+xml">
  <meta name="description" content="{DESC}">
  <link rel="canonical" href="{URL}">

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:title" content="{H1}">
  <meta property="og:description" content="{DESC}">
  <meta property="og:url" content="{URL}">
  <meta property="og:site_name" content="StartupCookie">
  <meta property="article:published_time" content="{PUB}">
  <meta property="article:modified_time" content="{PUB}">
  <meta property="article:author" content="Barbara Jovanovic">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{H1}">
  <meta name="twitter:description" content="{DESC}">

  '''
shared_head = src[styles_start:head_end]
extra_css = '''  <style>
    /* Study tables and bar charts: plain HTML and CSS, no libraries. */
    .article-body caption { caption-side: top; text-align: left; font-size: 14px; color: rgba(0,0,0,0.6); padding-bottom: 8px; }
    .article-body table.bars td.bar-col, .article-body table.bars th.bar-col { width: 45%; }
    .article-body .bar { display: block; height: 14px; background: #4F69EB; border-radius: 3px; min-width: 2px; }
    .article-body .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    .article-body .table-wrap table { min-width: 560px; }
    .article-body code { font-size: 15px; background: rgba(0,0,0,0.05); padding: 1px 5px; border-radius: 4px; }
    .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
    @media (max-width: 640px) { .article-body table { font-size: 14px; } .article-body th, .article-body td { padding: 8px 8px; } .article-body table.bars td.bar-col, .article-body table.bars th.bar-col { width: 30%; } }
  </style>

  '''
org = src[head_end:nav_start]
navs = src[nav_start:art_start]
article = f'''<!-- Article container -->
  <article class="max-w-[820px] mx-auto px-[20px] md:px-[40px] pt-[140px] md:pt-[200px] pb-[80px]">

    <!-- Breadcrumb -->
    <nav class="text-[14px] text-[rgba(0,0,0,0.5)] mb-[24px]">
      <a href="/" class="hover:text-black">Home</a>
      <span class="mx-[6px]">/</span>
      <a href="/guides/" class="hover:text-black">Guides</a>
      <span class="mx-[6px]">/</span>
      <span>Who AI recommends for AEO</span>
    </nav>

    <!-- Title -->
    <h1 class="font-lustria text-[36px] md:text-[56px] leading-[1.05] tracking-[-0.7px] md:tracking-[-1.1px] text-black mb-[24px]">{H1}</h1>

    <!-- Byline + published -->
    <div class="flex flex-wrap items-center gap-[12px] text-[14px] text-[rgba(0,0,0,0.5)] mb-[32px]">
      <span>By <a href="/about/" class="underline hover:text-black">Barbara Jovanovic</a> at StartupCookie</span>
      <span class="text-[rgba(0,0,0,0.2)]">|</span>
      <span class="updated">Published December 2026</span>
    </div>

    <!-- Article body -->
    <div class="article-body">
{body}
    </div>

  </article>

'''
footer = src[footer_start:ld_start]
article_ld = {
  "@context": "https://schema.org", "@type": "Article",
  "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
  "headline": H1, "description": DESC,
  "author": {"@type": "Person", "name": "Barbara Jovanovic", "url": "https://startupcookie.com/about/"},
  "publisher": {"@type": "Organization", "name": "StartupCookie", "url": "https://startupcookie.com",
                "logo": {"@type": "ImageObject", "url": "https://startupcookie.com/assets/logo-nav.svg"}},
  "datePublished": PUB, "dateModified": PUB, "articleSection": "AEO",
  "keywords": "AEO agency, answer engine optimization, generative engine optimization, GEO agency, AI search, ChatGPT, Claude, Google AI Overviews, original research, 2026",
  "isBasedOn": {"@type": "Dataset", "name": "Answers to four AEO-agency questions from ChatGPT, Claude and Google AI Overviews, Nov 4 to Dec 4, 2026",
                "url": URL + "data/README.md", "creator": {"@type": "Organization", "name": "StartupCookie"},
                "temporalCoverage": "2026-11-04/2026-12-04"},
}
crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://startupcookie.com/"},
  {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://startupcookie.com/guides/"},
  {"@type": "ListItem", "position": 3, "name": "Who AI recommends for AEO", "item": URL}]}
ld = "  <!-- JSON-LD schema blocks -->\n" + "".join(
    f'  <script type="application/ld+json">\n{json.dumps(b, indent=2, ensure_ascii=False)}\n  </script>\n\n' for b in (article_ld, crumbs))
tail = src[tail_start:]
out = head + shared_head + extra_css + org + navs + article + footer + ld + "  " + tail
dest = f"{repo}/guides/who-ai-recommends-aeo-agencies/index.html"
open(dest, "w", encoding="utf-8").write(out)
print("wrote", dest, len(out), "title", len(TITLE), "desc", len(DESC))
