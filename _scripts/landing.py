"""The landing page. What moves, and when, is in _docs/ui-spec.md, landing.css and landing.js."""
import html

BACK_CARD = '<rect class="back" x="196" y="180" width="440" height="500" rx="108" fill="#ffb02e"/>'
FRONT_CARD = ('<g class="front"><rect x="348" y="324" width="480" height="520" rx="116" fill="#fff"/>'
              '<path d="M472 594 556 678 708 494" fill="none" stroke="#1d5fc4" stroke-width="76" '
              'stroke-linecap="round" stroke-linejoin="round"/></g>')
ICON = f'<svg class="icon" viewBox="0 0 1024 1024" aria-hidden="true">{BACK_CARD}{FRONT_CARD}</svg>'
PERSON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="9" r="4"/><path d="M4 21a8 7 0 0 1 16 0z"/></svg>'
CHECK = '<path d="m30 52 14 14 27-32" pathLength="1"/>'


def head(texts, address, up, site):
    escape = html.escape
    return f"""<meta name="description" content="{escape(texts["statement"])}">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="website">
<meta property="og:title" content="Planlisto: {escape(texts["headline"])}">
<meta property="og:description" content="{escape(texts["platforms"])}">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{site}preview.png">
<script src="{up}landing.js"></script>
"""


def picture(folder, name, width, height, first=False):
    loading = 'fetchpriority="high"' if first else 'loading="lazy"'
    return (f'<img src="{folder}images/{name}.webp" width="{width}" height="{height}" alt="" '
            f'decoding="async" {loading}>')


def circle(state):
    """The app's status symbol: to do, in progress or done."""
    inside = {"todo": "", "doing": '<path class="half" d="M50 12a38 38 0 0 0 0 76z"/>', "done": CHECK}[state]
    return f'<svg class="circle {state}" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="44"/>{inside}</svg>'


def body(texts, labels, inline, up, folder, app_store_url):
    t = {key: inline(text) for key, text in texts.items()}
    store = (f'<a class="store" href="{app_store_url}">{t["get"]}</a>' if app_store_url
             else f'<span class="soon">{t["soon"]}</span>')
    steps = "\n".join(f"""<article class="step" style="--i:{index}">
<div class="words"><h2>{t[key]}</h2><p>{t[key + "Text"]}</p></div>
<div class="phone"><div class="screen">{picture(folder, "iphone-" + screen, 820, 1782)}</div></div>
</article>""" for index, (key, screen) in enumerate(
        [("work", "items"), ("detail", "item"), ("people", "people"), ("deadline", "deadline")]))
    rows = "\n".join(f'<li>{circle(state)}<span>{t[task]}</span><i class="face {color}">{PERSON}</i></li>'
                     for state, task, color in [("done", "task1", "green"), ("doing", "task2", "purple"),
                                                ("todo", "task3", "blue")])
    faces = "".join(f'<i class="face {color}">{PERSON}</i>' for color in ("purple", "green", "blue", "red"))
    return f"""<nav><a class="home" href="./">{ICON}Planlisto</a><a href="support">{labels["support"]}</a><a href="privacy">{labels["privacy"]}</a></nav>
<main>
<section class="scene opening" data-scene="pin"><div class="stage">
<header>{ICON}<p class="name">Planlisto</p><h1>{t["headline"]}</h1><p class="lead">{t["platforms"]}</p>{store}</header>
<div class="tablet"><div class="glow"></div><div class="screen">{picture(folder, "ipad-items", 2000, 1500, first=True)}</div></div>
<div class="phone"><div class="glow"></div><div class="screen">{picture(folder, "iphone-projects", 820, 1782)}</div></div>
</div></section>

<section class="statement" data-scene="pass"><p>{t["statement"]}</p></section>

<section class="scene status" data-scene="pin"><div class="stage">
<svg class="ring" viewBox="0 0 100 100" aria-hidden="true"><circle class="line" cx="50" cy="50" r="44"/><circle class="line orange" cx="50" cy="50" r="44"/><path class="half" d="M50 12a38 38 0 0 0 0 76z"/><circle class="full" cx="50" cy="50" r="46.5"/>{CHECK}</svg>
<div><h2><span class="todo">{t["todo"]}</span> <span class="doing">{t["doing"]}</span> <span class="done">{t["done"]}</span></h2><p>{t["status"]}</p></div>
</div></section>

<section class="scene phones" data-scene="pin"><div class="stage">
{steps}
</div></section>

<section class="scene sync" data-scene="pin"><div class="stage">
<div class="words"><h2>{t["sync"]}</h2><p>{t["syncText"]}</p></div>
<div class="family">
<div class="window">{picture(folder, "mac-items", 2000, 1260)}</div>
<div class="tablet"><div class="screen">{picture(folder, "ipad-items", 2000, 1500)}</div></div>
<div class="phone"><div class="screen">{picture(folder, "iphone-items", 820, 1782)}</div></div>
</div>
</div></section>

<section class="live">
<h2 data-reveal>{t["live"]}</h2>
<div class="cards">
<article data-reveal><div class="art"><ul class="rows">
{rows}
</ul></div><p>{t["change"]}</p></article>
<article data-reveal><div class="art"><div class="notice">{ICON}<div><strong>{t["task1"]}</strong><span>{t["notice"]}</span></div></div></div><p>{t["notify"]}</p></article>
<article data-reveal><div class="art"><div class="faces">{faces}<i class="face add"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></i></div></div><p>{t["invite"]}</p></article>
</div>
</section>

<section class="private" data-reveal>
<svg class="lock" viewBox="0 0 64 80" aria-hidden="true"><path d="M16 36V24a16 16 0 0 1 32 0v12"/><rect x="6" y="34" width="52" height="42" rx="12"/></svg>
<h2>{t["private"]}</h2>
<ul><li>{t["fact1"]}</li><li>{t["fact2"]}</li><li>{t["fact3"]}</li></ul>
</section>

<section class="plans">
<h2 data-reveal>{t["plans"]}</h2>
<div class="cards">
<article data-reveal><h3>{t["freeName"]}</h3><p>{t["freeText"]}</p></article>
<article data-reveal class="team"><h3>{t["teamName"]}</h3><p>{t["teamText"]}</p></article>
</div>
<div class="terms"><p>{t["pays"]}</p><p>{t["renews"]}</p></div>
</section>

<section class="end" data-reveal>{ICON}<h2>{t["headline"]}</h2>{store}<p>{t["requires"]}</p></section>
</main>"""
