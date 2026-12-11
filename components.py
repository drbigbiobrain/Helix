"""
components.py
Small functions that build HTML snippets for the interface
(DNA helix, cards, swipeable carousels, motif highlight).
They only build text; app.py shows them with st.markdown.
No biology logic here: all numbers are passed in.

IMPORTANT: Streamlit treats lines that start with 4 spaces as a code block,
so every snippet is joined into one line without indentation.
"""

import base64
import html

from theme import NUCLEOTIDE_COLORS


def dna_helix_html(rows=16, small=False):
    """Build the animated DNA double helix.

    Each row is one base pair: two dots and a rung between them.
    Every row starts its animation a little later (negative delay),
    so together the rows look like a twisting helix.
    """
    size_class = "helix"
    if small:
        size_class = "helix helix-small"
    parts = ['<div class="' + size_class + '"><div class="helix-glow"></div>']
    for row in range(rows):
        delay = -row * 0.2                                  # seconds
        partner_delay = delay - 1.6                         # half a turn later
        parts.append('<div class="base-pair">'
                     + '<div class="rung" style="animation-delay:' + str(delay) + 's"></div>'
                     + '<div class="dot dot-a" style="animation-delay:' + str(delay) + 's"></div>'
                     + '<div class="dot dot-b" style="animation-delay:' + str(partner_delay) + 's"></div>'
                     + '</div>')
    parts.append('</div>')
    return "".join(parts)


def login_hero_html():
    """Title, helix and subtitle shown on the left of the login page."""
    return ('<div class="hero fade-up">'
            + '<div class="eyebrow">FASTA Sequence Analyzer</div>'
            + '<div class="hero-title">Read the code<br><em>of life.</em></div>'
            + dna_helix_html(rows=16)
            + '<div class="hero-sub">Upload a FASTA file and explore composition, GC content, '
            + 'translation, motifs and comparisons, all in one place.</div></div>')


# The app logo: a sunset-gradient square with a small DNA double helix drawn on it.
# (The same drawing is saved as assets/logo.png for the browser tab icon.)
LOGO_SVG = ('<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="logo-gradient" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#b79ad8"/><stop offset="0.55" stop-color="#f4a3bd"/>'
            '<stop offset="1" stop-color="#ffc78f"/></linearGradient></defs>'
            '<rect width="32" height="32" rx="9" fill="url(#logo-gradient)"/>'
            '<g stroke="#2a1636" stroke-width="1.6" stroke-linecap="round" opacity="0.7">'
            '<line x1="13" y1="7" x2="19" y2="7"/><line x1="11.8" y1="10" x2="20.2" y2="10"/>'
            '<line x1="13" y1="13" x2="19" y2="13"/><line x1="13" y1="19" x2="19" y2="19"/>'
            '<line x1="11.8" y1="22" x2="20.2" y2="22"/><line x1="13" y1="25" x2="19" y2="25"/></g>'
            '<g fill="none" stroke="#2a1636" stroke-width="2.3" stroke-linecap="round">'
            '<path d="M16 4 C 20 6.5, 22 8, 22 10 C 22 12, 20 13.5, 16 16 C 12 18.5, 10 20, 10 22 C 10 24, 12 25.5, 16 28"/>'
            '<path d="M16 4 C 12 6.5, 10 8, 10 10 C 10 12, 12 13.5, 16 16 C 20 18.5, 22 20, 22 22 C 22 24, 20 25.5, 16 28"/>'
            '</g></svg>')


def brand_html():
    """App name with the DNA logo (used in the sidebar and on the login page)."""
    return '<div class="brand">' + LOGO_SVG + 'Helix</div>'


def user_chip_html(username):
    """Round avatar with the first letter of the name, plus the name."""
    first_letter = username[0].upper()
    return ('<div class="user-chip"><div class="avatar">' + first_letter + '</div><div>'
            + '<div class="user-name">' + html.escape(username.capitalize()) + '</div>'
            + '<div class="user-role">Signed in</div></div></div>')


def greeting_html(greeting_word, username, subtitle):
    """Big greeting at the top of the dashboard, e.g. 'Good evening, Demo'."""
    return ('<div class="fade-up"><div class="greeting">' + greeting_word + ', <span>'
            + html.escape(username.capitalize()) + '</span></div>'
            + '<div class="subtitle">' + html.escape(subtitle) + '</div></div>')


def stat_card_html(label, value, note):
    """One statistic card: small label, big number, small note."""
    return ('<div class="stat-card fade-up"><div class="stat-label">' + label + '</div>'
            + '<div class="stat-value">' + str(value) + '</div>'
            + '<div class="stat-note">' + note + '</div></div>')


def composition_bar_html(percents):
    """A thin bar split into A, T, G, C coloured parts (widths = percentages)."""
    parts = '<div class="comp-bar">'
    for base in ["A", "T", "G", "C"]:
        parts += ('<span style="width:' + str(percents[base]) + '%;background:'
                  + NUCLEOTIDE_COLORS[base] + '"></span>')
    return parts + '</div>'


def legend_html():
    """Small coloured dots explaining which colour is which base."""
    parts = '<div class="legend">'
    for base in ["A", "T", "G", "C"]:
        parts += '<i style="background:' + NUCLEOTIDE_COLORS[base] + '"></i>' + base
    return parts + '</div>'


def sequence_card_html(record, length, gc_percent, percents):
    """One swipeable card for one sequence. percents is None for invalid sequences."""
    description = record["description"]
    if description == "":
        description = "No description"
    card = ('<div class="seq-card"><div class="seq-id">' + html.escape(record["id"]) + '</div>'
            + '<div class="seq-desc">' + html.escape(description) + '</div>'
            + '<span class="pill">' + str(length) + ' bp</span>')
    if percents is None:
        bad = " ".join(record["bad_characters"])
        if bad == "":
            bad = "empty"
        card += '<span class="pill pill-bad">Invalid: ' + html.escape(bad) + '</span>'
    else:
        card += '<span class="pill">GC ' + str(gc_percent) + '%</span>' + composition_bar_html(percents)
    return card + '</div>'


def carousel_html(cards):
    """Put a list of card HTML strings into one horizontal, swipeable row."""
    return '<div class="carousel">' + "".join(cards) + '</div>'


def chart_slide_html(title, png_bytes):
    """One chart slide: the PNG is embedded as base64 text inside an <img> tag."""
    encoded = base64.b64encode(png_bytes).decode("ascii")
    return ('<div class="chart-slide"><img src="data:image/png;base64,' + encoded
            + '" alt="' + title + '"></div>')


def highlight_motif_html(sequence, positions, motif_length):
    """Return the sequence with every base inside a motif hit highlighted."""
    covered = []
    for position in positions:
        for index in range(position - 1, position - 1 + motif_length):
            covered.append(index)
    text = ""
    for index in range(len(sequence)):
        if index in covered:
            text += '<span class="motif-hit">' + sequence[index] + '</span>'
        else:
            text += sequence[index]
    return '<div class="sequence-box">' + text + '</div>'
