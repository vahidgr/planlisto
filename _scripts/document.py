"""The support and privacy pages: an opening, then one part per heading."""
from landing import BACK_CARD

QUESTION = '<path class="mark" d="M500 520a88 88 0 1 1 130 77c-30 17-42 34-42 62"/><circle class="solid" cx="588" cy="738" r="36"/>'
LOCK = ('<path class="mark shackle" d="M516 590v-62a72 72 0 0 1 144 0v62"/>'
        '<rect class="solid" x="466" y="574" width="244" height="188" rx="50"/>')
CHEVRON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg>'


def parts(blocks):
    """The blocks before the first heading, then (heading, blocks) for each heading."""
    opening, sections = [], []
    for block in blocks:
        if block[0] == "h2":
            sections.append((block, []))
        else:
            (sections[-1][1] if sections else opening).append(block)
    return opening, sections


def top(mark, blocks, flow):
    return f"""<header class="top" data-scene="leave">
<svg class="symbol" viewBox="170 150 690 720" aria-hidden="true">{BACK_CARD}<g class="front"><rect x="348" y="324" width="480" height="520" rx="116" fill="#fff"/>{mark}</g></svg>
{flow(blocks)}
</header>"""


def support(blocks, inline, flow):
    opening, sections = parts(blocks)
    questions = "\n".join(f"""<details{f' id="{anchor}"' if anchor else ""}>
<summary><h2>{inline(text)}</h2>{CHEVRON}</summary>
<div class="answer">
{flow(answer)}
</div>
</details>""" for (_, anchor, text), answer in sections)
    return f"""<main>
{top(QUESTION, opening, flow)}
<div class="questions">
{questions}
</div>
</main>"""


def privacy(blocks, inline, flow):
    opening, sections = parts(blocks)
    *opening, summary = opening
    texts = "\n".join(f"""<section data-reveal>
<h2>{inline(text)}</h2>
<div class="text">
{flow(section)}
</div>
</section>""" for (_, _, text), section in sections)
    return f"""<main>
{top(LOCK, opening, flow)}
<div class="statement" data-scene="pass">{flow([summary])}</div>
<div class="policy">
{texts}
</div>
</main>"""
