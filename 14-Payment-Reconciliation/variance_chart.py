"""Render the signed movement bridge using only reconciled integer amounts."""
from html import escape


def bridge(rows, totals):
    usd, = [t for t in totals if t["currency"] == "USD"]
    if len({usd[f"{system}_minor"] for system in ("platform", "processor", "ledger")}) != 1:
        raise ValueError("Review the matched-total narrative before refreshing the chart")
    items = [(r["movement"], int(r["ledger_less_platform_minor"])) for r in rows
             if r["platform_ccy"] == "USD" and r["ledger_less_platform_minor"]]
    if len(items) != 4 or sum(v for _, v in items):
        raise ValueError("Unexpected movement bridge. Revisit the report.")
    gross = sum(abs(v) for _, v in items)
    max_size = max(abs(v) for _, v in items)
    bars = []
    for i, (name, amount) in enumerate(items):
        y = 94 + i * 43
        start = 795
        w = round(155 * abs(amount) / max_size)
        left = start - w if amount < 0 else start
        color = "#ffae86" if amount < 0 else "#63dfbe"
        anchor = "end" if amount < 0 else "start"
        label = left - 12 if amount < 0 else left + w + 12
        bars.append(f'<text x="460" y="{y+7}" font-size="21">{escape(name)}</text>')
        bars.append(f'<rect x="{left}" y="{y-10}" width="{w}" height="20" rx="3" fill="{color}"/>')
        bars.append(f'<text x="{label}" y="{y+7}" text-anchor="{anchor}" fill="{color}" font-size="20">{amount/100:+.2f}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="282" viewBox="0 0 1100 282" role="img" aria-labelledby="title desc">
<title id="title">Three-way reconciliation of synthetic payments</title>
<desc id="desc">The batch totals match. Four signed posting differences sum to zero.</desc>
<rect width="1100" height="282" fill="#102e39" rx="16"/>
<g font-family="Arial, sans-serif" fill="#ffffff">
<text x="40" y="49" font-size="16" letter-spacing="2" fill="#96e9d6">SYNTHETIC BATCH  /  USD</text>
<text x="38" y="114" font-size="56" font-weight="700">{int(usd['platform_minor'])/100:.2f}</text>
<text x="40" y="149" font-size="21" fill="#d0e7ea">Same total in all three systems</text>
<path d="M40 177H372 M420 32V250" stroke="#42616a"/>
<text x="40" y="214" font-size="25" font-weight="700">0.00</text>
<text x="192" y="214" font-size="25" font-weight="700">{gross/100:.2f}</text>
<text x="40" y="242" font-size="17" fill="#c6dee1">Net gap</text>
<text x="192" y="242" font-size="17" fill="#c6dee1">Absolute gaps</text>
<text x="460" y="49" font-size="16" letter-spacing="1.6" fill="#96e9d6">LEDGER MINUS PLATFORM  /  USD</text>
<path d="M795 70V248" stroke="#75979c" stroke-width="2"/>
{chr(10).join(bars)}
</g></svg>
"""
