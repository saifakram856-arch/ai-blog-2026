#!/usr/bin/env python3
"""
build.py — Full automation for AI Tools DAILY blog.

What it does:
  1. If --auto is passed and today's post does not exist, creates it (rotating topics).
  2. Converts every posts/*.md into posts/*.html using the site template.
  3. Reads existing posts/*.html that have no .md source so they still appear.
  4. Regenerates index.html with cards for ALL posts (newest first).

Usage:
  python build.py          # normal build
  python build.py --auto   # create today's post if missing, then build
"""

import os
import re
import sys
import glob
from datetime import date, datetime

POSTS_DIR = "posts"
SITE_TITLE = "AI Tools DAILY"
SITE_TAGLINE = "Free traffic, SEO, and monetization strategies for bloggers in 2026"

# ---------- Daily topic pool (rotates by day of year) ----------
TOPIC_POOL = [
    {
        "title": "How to Get Your First 1,000 Blog Visitors",
        "labels": "traffic, seo, beginners, 2026",
        "desc": "A practical roadmap for getting your first 1,000 blog visitors using search, social, and community channels.",
        "body": """Getting your first 1,000 visitors is the hardest milestone for any new blog. Here is the exact path that works.

## Step 1: Pick One Narrow Topic

Do not blog about "technology". Blog about "AI writing tools for freelance copywriters". Narrow topics rank faster because competition is smaller and your expertise shows.

## Step 2: Publish 10 Posts Before Promoting

Search engines need a reason to trust a site. Ten solid posts on one topic create that signal. Each post should answer one specific question completely.

## Step 3: Use Long-Tail Keywords

Target phrases with low competition and clear intent. Tools like Google Keyword Planner, Answer the Public, and Search Console are free.

## Step 4: Share Where Your Readers Already Are

Find three communities where your audience asks questions: a subreddit, a Facebook group, and a forum. Answer real questions first, link second.

## Step 5: Track What Actually Works

Open Search Console weekly. Look for queries where you rank 5-15. Those pages are one small edit away from page one.

## Timeline Expectation

Most blogs reach 1,000 visitors somewhere between month two and month four. Consistency matters far more than writing volume."""
    },
    {
        "title": "Adsterra vs AdSense: Which Pays More in 2026",
        "labels": "monetization, adsterra, adsense, 2026",
        "desc": "An honest comparison of Adsterra and Google AdSense in 2026: approval, CPM rates, ad formats and which fits a new blog.",
        "body": """Choosing your first ad network decides how fast you start earning. Here is the honest comparison.

## Approval

AdSense reviews content quality and can reject new blogs. Adsterra approves quickly and sets no minimum traffic requirement, which makes it the practical starting point.

## CPM and Fill Rate

AdSense often pays higher CPM on premium English traffic. Adsterra pays lower per impression but fills nearly everything, and it works on geographies AdSense ignores.

## Ad Formats

AdSense offers display and in-article units. Adsterra adds popunder, social bar, in-page push and smartlink. That variety matters when your traffic is mostly mobile.

## The Practical Strategy

Run Adsterra first to earn from day one. Apply to AdSense once you have 30+ quality posts and steady traffic. Then compare revenue per thousand visits and keep whichever performs better.

## Watch Out For

Popunder and push formats pay well but can hurt user experience. Cap them, and never place more than one popunder per visitor."""
    },
    {
        "title": "Why Your Blog Is Not Ranking Yet",
        "labels": "seo, indexing, google, 2026",
        "desc": "Six common reasons new blog posts fail to rank, and the specific fix for each one.",
        "body": """Most new posts do not fail because the writing is bad. They fail for one of these six reasons.

## 1. Not Indexed

Submit your URL in Search Console under URL Inspection. If it is not indexed, nothing else matters.

## 2. Zero Internal Links

A page nobody links to is a page Google ignores. Add two or three internal links from older posts to every new post.

## 3. Too Competitive a Keyword

Ranking for "best VPN" is not realistic on a new domain. Start with phrases that have clear intent and low competition.

## 4. Thin Content

Under roughly 800 words rarely satisfies a competitive query. Depth means covering the follow-up questions a reader would ask.

## 5. Slow Pages

Heavy images and third-party scripts hurt Core Web Vitals. Compress images and load ad scripts after content.

## 6. No Freshness Signal

Add the current year to titles and update older posts every few months. Search engines reward maintained content.

## What To Do This Week

Pick your three most important posts. Fix internal links, add a FAQ section, and request indexing. That single action usually moves more rankings than writing five new posts."""
    },
    {
        "title": "How to Write Posts That AI Search Engines Cite",
        "labels": "geo, ai-search, content, 2026",
        "desc": "How to structure blog posts so ChatGPT, Perplexity and AI Overviews quote and link to your content.",
        "body": """AI assistants now answer a large share of informational queries. Being cited by them is the new page one.

## Answer First, Explain Second

Open each post with a direct two-sentence answer. AI systems extract the clearest, most self-contained statement they can find.

## Use Structure, Not Decoration

Headings that read like questions. Numbered steps. Comparison tables. These formats are the easiest for a model to lift cleanly.

## Include Specifics

Numbers, tool names, prices, dates, measurements. Vague claims get skipped; precise claims get quoted.

## Create Original Data

Your own test results, screenshots or survey numbers cannot be generated by an AI from nothing. That is exactly why they get cited.

## Keep an FAQ Section

Three to six real questions with short answers. This is the single highest-yield section for AI citation.

## Do Not

Do not stuff keywords. Do not hide content behind scripts. Do not write five hundred words to say what fits in fifty."""
    },
    {
        "title": "Building a Content Calendar You Can Actually Follow",
        "labels": "productivity, content, planning, 2026",
        "desc": "A simple content calendar system for solo bloggers that survives real life and keeps publishing consistent.",
        "body": """Most content calendars fail because they plan for an ideal week. Here is a system built for real life.

## Plan In Clusters, Not Single Posts

Pick one topic cluster per month. Six posts on one subject rank faster than six posts on six subjects, and each one links to the others naturally.

## Two Posts a Week Is Enough

One short practical post and one longer pillar piece. Consistency beats volume, and two per week is sustainable for years.

## Keep a Bank of Ideas

Every question you answer in a comment, forum or email goes into a list. When it is time to write, you never start from a blank page.

## Batch the Boring Parts

Write three posts in one sitting. Do images in one session. Schedule them separately. Switching costs more time than writing.

## Review Monthly

Check Search Console for pages with impressions but low clicks. Rewriting those titles is faster return than writing new articles.

## The Rule That Matters

Published and imperfect beats drafted and perfect. A mediocre post that exists can rank. A perfect draft cannot."""
    },
    {
        "title": "Free Ways to Promote a New Blog Post",
        "labels": "promotion, social, traffic, 2026",
        "desc": "Ten free promotion channels for new blog posts, ranked by effort against realistic traffic payoff.",
        "body": """You do not need an ad budget to get a new post seen. These channels cost only time.

## Highest Payoff

Answer real questions on Quora and Reddit where your post solves the exact problem. One good answer can send traffic for years.

## Social With Substance

Post the core insight as text, then link the article. Native text posts outperform bare links on every platform.

## Pinterest

Pins keep sending traffic months later. Create one vertical graphic per post and write a keyword-rich description.

## Email

Even fifty subscribers beat social algorithm changes. Add a subscribe box and send a weekly digest.

## Communities

Discord servers, Facebook groups and niche forums reward members who help first and link second.

## Medium and Republishing

Republish with a canonical link pointing to your site so you keep the SEO credit.

## What To Skip

Paid engagement, click exchanges and traffic bots. They violate every ad network's terms and get accounts closed."""
    },
    {
        "title": "How Much Traffic You Need to Earn $500 a Month",
        "labels": "monetization, revenue, traffic, 2026",
        "desc": "The actual traffic numbers behind $500 a month from display ads, and what changes the math.",
        "body": """Revenue from display ads is a simple multiplication. Here is the honest arithmetic.

## The Formula

Monthly revenue = (monthly pageviews / 1000) x RPM. RPM is what you earn per thousand pageviews.

## Realistic RPM Ranges

Low-value geographies and popunder-heavy setups often earn two to five dollars RPM. English-language search traffic with display and native ads typically earns eight to twenty. Finance and software niches can exceed thirty.

## Hitting $500

At ten dollars RPM you need fifty thousand pageviews per month. At twenty-five dollars RPM you need twenty thousand. The same revenue, less than half the traffic.

## What Raises RPM

Higher-intent niches, desktop traffic, above-the-fold placement, native ad units, and a second network competing for the same slot.

## What Lowers RPM

Mobile-only traffic from low-value geographies, too many ad units, and slow pages where ads fail to render.

## The Practical Path

Pick a commercially valuable niche before you write anything. Then every hour of traffic work is worth two or three times as much."""
    },
    {
        "title": "Blog SEO Checklist Before You Hit Publish",
        "labels": "seo, checklist, blogging, 2026",
        "desc": "The eight-point SEO checklist to run before publishing any blog post.",
        "body": """Run this checklist every time. It takes six minutes and prevents the most common ranking mistakes.

## The Eight Checks

1. Title contains the primary keyword and stays under sixty characters.
2. Meta description is 140-160 characters and states the benefit.
3. One H1 only, with H2 sections that read like questions.
4. The primary keyword appears naturally in the first hundred words.
5. Two or three internal links to related posts, with descriptive anchor text.
6. Every image has descriptive alt text and a compressed file size.
7. A short FAQ section with three to six real questions.
8. A clean, short permalink.

## After Publishing

Request indexing in Search Console. Share to two channels. Add the post to one older post as an internal link.

## Weekly Maintenance

Pick one older post and improve it. Internal links, fresh details, better title. That work compounds."""
    },
]


def today_str():
    return date.today().isoformat()


def create_daily_post():
    """Create today's markdown post if it does not exist. Rotate topic by day-of-year."""
    os.makedirs(POSTS_DIR, exist_ok=True)
    today = today_str()
    path = os.path.join(POSTS_DIR, f"daily-{today}.md")

    if os.path.exists(path):
        print(f"Today's post already exists: {path}")
        return path

    topic = TOPIC_POOL[date.today().timetuple().tm_yday % len(TOPIC_POOL)]

    content = f"""---
title: {topic['title']}
date: {datetime.now().strftime('%B %d, %Y')}
labels: {topic['labels']}
description: {topic['desc']}
---

{topic['body']}

Published {today}.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Created today's post: {path}")
    return path


def md_to_html(md_text):
    """Lightweight Markdown to HTML conversion."""
    text = md_text

    text = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', text)

    lines = text.split('\n')
    out = []
    in_ul = False
    in_ol = False

    for line in lines:
        ordered = re.match(r'^\d+\.\s+(.*)$', line)
        bullet = re.match(r'^[-*]\s+(.*)$', line)

        if ordered:
            if in_ul:
                out.append('</ul>'); in_ul = False
            if not in_ol:
                out.append('<ol>'); in_ol = True
            out.append(f'<li>{ordered.group(1)}</li>')
            continue

        if bullet:
            if in_ol:
                out.append('</ol>'); in_ol = False
            if not in_ul:
                out.append('<ul>'); in_ul = True
            out.append(f'<li>{bullet.group(1)}</li>')
            continue

        if in_ul:
            out.append('</ul>'); in_ul = False
        if in_ol:
            out.append('</ol>'); in_ol = False

        out.append(line)

    if in_ul:
        out.append('</ul>')
    if in_ol:
        out.append('</ol>')

    text = '\n'.join(out)

    blocks = []
    for block in text.split('\n\n'):
        b = block.strip()
        if not b:
            continue
        if b.startswith('<'):
            blocks.append(b)
        else:
            blocks.append(f'<p>{b}</p>')

    return '\n'.join(blocks)


POST_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | {site}</title>
  <meta name="description" content="{desc}">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.7; color: #1a1a1a; background: #fff; }}
    header {{ background: #ff6b35; color: #fff; padding: 36px 20px; text-align: center; }}
    header h1 {{ font-size: 30px; margin-bottom: 8px; }}
    header p {{ font-size: 15px; opacity: .95; }}
    .container {{ max-width: 800px; margin: 32px auto; padding: 0 20px; }}
    h2 {{ font-size: 22px; margin: 28px 0 12px; color: #2c3e50; }}
    h3 {{ font-size: 18px; margin: 22px 0 10px; color: #34495e; }}
    p {{ margin-bottom: 16px; }}
    ul, ol {{ margin: 0 0 16px 22px; }}
    li {{ margin-bottom: 7px; }}
    strong {{ color: #ff6b35; }}
    a {{ color: #ff6b35; }}
    .meta {{ color: #666; font-size: 14px; margin-bottom: 26px; border-bottom: 1px solid #eee; padding-bottom: 12px; }}
    .labels {{ margin-top: 28px; font-size: 13px; color: #888; }}
    .back {{ display: inline-block; margin-top: 32px; color: #ff6b35; text-decoration: none; font-weight: 700; }}
    .ad-slot {{ background: #f8f8f8; border: 2px dashed #e0e0e0; border-radius: 8px; min-height: 90px; margin: 28px 0; display: flex; align-items: center; justify-content: center; color: #888; font-size: 13px; text-align: center; padding: 10px; }}
    .ad-slot strong {{ color: #ff6b35; }}
    footer {{ margin-top: 50px; border-top: 1px solid #eee; padding: 30px 20px; text-align: center; color: #888; font-size: 13px; }}
  </style>
</head>
<body>
  <header>
    <h1><a href="../index.html" style="color:#fff;text-decoration:none;">{site}</a></h1>
    <p>{tagline}</p>
  </header>

  <div class="container">
    <!-- Ad Slot: header banner -->
    <div class="ad-slot"><strong>ADSTERRA BANNER 728x90</strong><br><span>Paste your ad code here</span></div>

    <h1 style="font-size:26px;margin-bottom:10px;">{title}</h1>
    <div class="meta">Published: {date} | {site}</div>

{content}

    <div class="ad-slot"><strong>ADSTERRA PUSH 320x50</strong><br><span>Paste your ad code here</span></div>

    <div class="labels"><strong>Labels:</strong> {labels}</div>
    <br>
    <a href="../index.html" class="back">&larr; Back to Home</a>
  </div>

  <footer><p>&copy; 2026 {site}.</p></footer>
</body>
</html>
"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{site} &mdash; Free Traffic &amp; Monetization Blog</title>
  <meta name="description" content="{tagline}">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1a1a1a; background: #fff; }}
    header {{ background: #ff6b35; color: #fff; padding: 40px 20px; text-align: center; }}
    header h1 {{ font-size: 32px; margin-bottom: 8px; }}
    header p {{ font-size: 15px; opacity: .95; }}
    .container {{ max-width: 800px; margin: 36px auto; padding: 0 20px; }}
    .post-card {{ border: 1px solid #e0e0e0; border-radius: 12px; padding: 22px; margin-bottom: 20px; transition: transform .2s; }}
    .post-card:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,.08); }}
    .post-card h2 {{ font-size: 21px; margin: 8px 0 10px; }}
    .post-card h2 a {{ color: #2c3e50; text-decoration: none; }}
    .post-card h2 a:hover {{ color: #ff6b35; }}
    .post-card p {{ color: #555; font-size: 15px; margin-bottom: 12px; }}
    .post-meta {{ color: #888; font-size: 13px; margin-bottom: 12px; }}
    .labels {{ font-size: 12px; color: #ff6b35; font-weight: 700; text-transform: uppercase; letter-spacing: .4px; }}
    .read-more {{ display: inline-block; color: #ff6b35; text-decoration: none; font-weight: 600; font-size: 14px; }}
    .read-more:hover {{ text-decoration: underline; }}
    .ad-slot {{ background: #f8f8f8; border: 2px dashed #e0e0e0; border-radius: 8px; min-height: 90px; margin: 28px 0; display: flex; align-items: center; justify-content: center; color: #888; font-size: 13px; text-align: center; padding: 10px; }}
    .ad-slot strong {{ color: #ff6b35; }}
    footer {{ margin-top: 50px; border-top: 1px solid #eee; padding: 34px 20px; text-align: center; color: #888; font-size: 13px; }}
  </style>
</head>
<body>
  <header>
    <h1>{site}</h1>
    <p>{tagline}</p>
  </header>

  <div class="container">
    <!-- Ad Slot 1: header banner -->
    <div class="ad-slot"><strong>ADSTERRA BANNER 728x90</strong><br><span>Paste your ad code here</span></div>

    <h2 style="font-size:20px;margin-bottom:18px;color:#2c3e50;">Latest Posts</h2>

{cards}

    <!-- Ad Slot 2: native -->
    <div class="ad-slot"><strong>ADSTERRA NATIVE 300x250</strong><br><span>Paste your ad code here</span></div>

    <!-- Ad Slot 3: push -->
    <div class="ad-slot"><strong>ADSTERRA PUSH 320x50</strong><br><span>Paste your ad code here</span></div>
  </div>

  <footer><p>&copy; 2026 {site}. Built for free traffic and monetization.</p></footer>
</body>
</html>
"""


def parse_frontmatter(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        raw = f.read()

    title = os.path.basename(filepath).replace('.md', '').replace('-', ' ').title()
    pdate = datetime.now().strftime('%B %d, %Y')
    labels = "blogging, 2026"
    desc = ""
    body = raw

    if raw.startswith('---'):
        parts = raw.split('---', 2)
        if len(parts) >= 3:
            for line in parts[1].strip().split('\n'):
                if ':' in line:
                    key, val = line.split(':', 1)
                    key = key.strip().lower()
                    val = val.strip().strip('"').strip("'")
                    if key == 'title':
                        title = val
                    elif key == 'date':
                        pdate = val
                    elif key == 'labels':
                        labels = val
                    elif key == 'description':
                        desc = val
            body = parts[2].strip()

    return title, pdate, labels, desc, body


def build():
    os.makedirs(POSTS_DIR, exist_ok=True)
    posts = []

    # 1. Convert markdown posts
    for md_path in sorted(glob.glob(os.path.join(POSTS_DIR, '*.md'))):
        title, pdate, labels, desc, body = parse_frontmatter(md_path)
        html_body = md_to_html(body)
        slug = os.path.basename(md_path).replace('.md', '.html')

        page = POST_TEMPLATE.format(
            title=title, site=SITE_TITLE, tagline=SITE_TAGLINE,
            desc=desc or title, date=pdate, labels=labels, content=html_body
        )
        with open(os.path.join(POSTS_DIR, slug), 'w', encoding='utf-8') as f:
            f.write(page)

        plain = re.sub(r'<[^>]+>', '', html_body)
        plain = re.sub(r'\s+', ' ', plain).strip()

        posts.append({
            'slug': slug, 'title': title, 'date': pdate,
            'labels': labels, 'preview': plain[:180] + '...'
        })
        print(f"  built {slug}")

    # 2. Include pre-existing html posts with no md source
    md_slugs = {p['slug'] for p in posts}
    for html_path in sorted(glob.glob(os.path.join(POSTS_DIR, '*.html'))):
        slug = os.path.basename(html_path)
        if slug in md_slugs:
            continue
        with open(html_path, 'r', encoding='utf-8') as f:
            src = f.read()

        t = re.search(r'<title>(.*?)</title>', src, re.S)
        title = t.group(1).split('|')[0].strip() if t else slug.replace('.html', '').replace('-', ' ').title()

        d = re.search(r'<meta name="description" content="(.*?)"', src, re.S)
        desc = d.group(1).strip() if d else ""

        if not desc:
            paras = re.findall(r'<p>(.*?)</p>', src, re.S)
            for p in paras:
                clean = re.sub(r'<[^>]+>', '', p).strip()
                if len(clean) > 80:
                    desc = clean[:180] + '...'
                    break

        posts.append({
            'slug': slug, 'title': title, 'date': 'December 2026',
            'labels': 'blogging, 2026', 'preview': desc or title
        })
        print(f"  kept  {slug}")

    if not posts:
        print("No posts found.")
        return

    posts.sort(key=lambda p: p['slug'].startswith('daily-') and '' or p['date'], reverse=False)
    # Newest daily posts first, then others by title-insensitive date string
    posts.sort(key=lambda p: p['slug'], reverse=True)

    cards = []
    for p in posts:
        cards.append(
            f'<div class="post-card">\n'
            f'      <div class="labels">{p["labels"]}</div>\n'
            f'      <h2><a href="posts/{p["slug"]}">{p["title"]}</a></h2>\n'
            f'      <p>{p["preview"]}</p>\n'
            f'      <div class="post-meta">&#128197; {p["date"]}</div>\n'
            f'      <a href="posts/{p["slug"]}" class="read-more">Read more &rarr;</a>\n'
            f'    </div>'
        )

    index = INDEX_TEMPLATE.format(
        site=SITE_TITLE, tagline=SITE_TAGLINE, cards='\n\n    '.join(cards)
    )
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(index)

    print(f"\nDone. {len(posts)} posts + index.html generated.")


if __name__ == '__main__':
    if '--auto' in sys.argv:
        create_daily_post()
    build()
