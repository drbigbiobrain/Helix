"""
theme.py
Everything about LOOKS lives here:
  1. The Miami Sunset colours, in a DARK and a LIGHT version
  2. One CSS string, split into commented sections
  3. The matplotlib style used by every chart
No biology logic in this file.
"""

# ---------------------------------------------------------------
# 1. COLOURS
# Miami Sunset: lavender (#b79ad8) -> pink (#f4a3bd) -> peach (#ffc78f),
# deep purple (#7a5aa8) and dark plum (#3b1f4a).
# ---------------------------------------------------------------

# Each nucleotide always has the SAME colour, in every chart and in both modes
NUCLEOTIDE_COLORS = {"A": "#ef7fa8", "T": "#9b7fd4", "G": "#f6a964", "C": "#5ab5c9"}

MIAMI_GRADIENT = "linear-gradient(135deg, #b79ad8 0%, #f4a3bd 55%, #ffc78f 100%)"

DARK_MODE = {
    "background": ("radial-gradient(900px 520px at 88% -8%, rgba(183,154,216,0.20), transparent 60%), "
                   "radial-gradient(700px 520px at -8% 35%, rgba(244,163,189,0.12), transparent 60%), "
                   "radial-gradient(900px 600px at 50% 115%, rgba(255,199,143,0.08), transparent 60%), #140e1c"),
    "sidebar": "#18111f",
    "card": "#1f1628",
    "card_hover": "#281d33",
    "input": "#1a1222",
    "border": "rgba(255, 255, 255, 0.08)",
    "border_strong": "rgba(255, 255, 255, 0.18)",
    "text": "#f3eaf8",
    "muted": "#a996bb",
    "accent": "#f4a3bd",
    "ring": "rgba(244, 163, 189, 0.25)",
    "tag": "rgba(183, 154, 216, 0.22)",
    "on_gradient": "#2a1636",
    "shadow": "0 12px 32px rgba(0, 0, 0, 0.35)",
    "chart_bg": "#1f1628",
    "chart_text": "#f3eaf8",
    "chart_muted": "#a996bb",
    "chart_grid": "#362a45",
}

LIGHT_MODE = {
    "background": ("radial-gradient(900px 520px at 88% -8%, rgba(183,154,216,0.35), transparent 60%), "
                   "radial-gradient(700px 520px at -8% 35%, rgba(244,163,189,0.25), transparent 60%), "
                   "radial-gradient(900px 600px at 50% 115%, rgba(255,199,143,0.30), transparent 60%), #f8f3f9"),
    "sidebar": "#fcf9fd",
    "card": "#ffffff",
    "card_hover": "#f8f2fb",
    "input": "#faf6fc",
    "border": "#ece1f1",
    "border_strong": "#d9c8e3",
    "text": "#2e1d3b",
    "muted": "#7a6789",
    "accent": "#7a5aa8",
    "ring": "rgba(122, 90, 168, 0.20)",
    "tag": "rgba(183, 154, 216, 0.30)",
    "on_gradient": "#2a1636",
    "shadow": "0 10px 28px rgba(90, 60, 120, 0.08)",
    "chart_bg": "#ffffff",
    "chart_text": "#2e1d3b",
    "chart_muted": "#7a6789",
    "chart_grid": "#efe6f3",
}


def get_palette(dark_mode):
    """Return the dark or the light version of the Miami Sunset colours."""
    if dark_mode:
        return DARK_MODE
    return LIGHT_MODE


# ---------------------------------------------------------------
# 2. THE CSS STRING
# Words like __TEXT__ are placeholders. build_css() replaces them with
# real colours. (We avoid str.format because CSS uses { } a lot.)
# ---------------------------------------------------------------
CSS_TEMPLATE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500&display=swap');

/* ===== 1. PAGE BACKGROUND AND WIDTH ===== */
.stApp { background: __BACKGROUND__; background-attachment: fixed; color: __TEXT__; }
.block-container { padding-top: 3.2rem; padding-bottom: 3rem; max-width: 1240px; }

/* ===== 2. STREAMLIT CHROME =====
   Hide only the menu, deploy button and footer.
   The header stays (transparent) because it holds the button
   that re-opens the sidebar after you close it. */
#MainMenu, footer, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
.stDeployButton, [data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] { visibility: visible !important; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button {
  background: __CARD__ !important; border: 1px solid __BORDER__ !important;
  border-radius: 12px !important; color: __TEXT__ !important; }

/* ===== 3. FONTS AND TEXT ===== */
.stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea,
.stApp button, .stApp td, .stApp th, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif; }
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }
.stApp [data-testid="stMarkdownContainer"] p, .stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stWidgetLabel"] p, .stApp label { color: __TEXT__; font-size: 15px; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: __TEXT__; letter-spacing: -0.01em; }
.stApp h2 { font-size: 22px; font-weight: 700; }
.stApp h3 { font-size: 17px; font-weight: 700; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p {
  color: __MUTED__; font-size: 13px; }
.stApp hr { border-color: __BORDER__; }
[data-testid="stCheckbox"] p, [data-testid="stToggle"] p { color: __TEXT__ !important; }

/* ===== 4. SIDEBAR ===== */
[data-testid="stSidebar"] { background: __SIDEBAR__; border-right: 1px solid __BORDER__; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label { color: __TEXT__; }

/* ===== 5. BUTTONS =====
   Normal buttons are quiet cards; "primary" buttons use the sunset gradient. */
.stApp button[data-testid^="stBaseButton-secondary"], [data-testid="stDownloadButton"] button,
[data-testid="stPopover"] button {
  background: __CARD__; color: __TEXT__; border: 1px solid __BORDER__; border-radius: 12px;
  font-weight: 600; transition: all 0.15s ease; width: 100%; }
.stApp button[data-testid^="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover,
[data-testid="stPopover"] button:hover {
  border-color: __ACCENT__; color: __TEXT__; transform: translateY(-1px); background: __CARD_HOVER__; }
.stApp button[data-testid^="stBaseButton-primary"] {
  background: __GRADIENT__; color: __ON_GRADIENT__; border: none; border-radius: 12px;
  font-weight: 700; width: 100%; box-shadow: 0 8px 22px rgba(244, 163, 189, 0.28); transition: all 0.15s ease; }
.stApp button[data-testid^="stBaseButton-primary"]:hover { transform: translateY(-1px); filter: brightness(1.04);
  color: __ON_GRADIENT__; }
.stApp button p { color: inherit !important; font-weight: inherit; font-size: 14px; }

/* ===== 6. TEXT AND SELECT BOXES =====
   Streamlit paints these with its OWN light/dark colours, which may not
   match our mode. So we repaint every part of them with !important. */
[data-testid="stTextInput"] div, [data-testid="stSelectbox"] div, [data-testid="stMultiSelect"] div,
[data-testid="stNumberInput"] div, [data-testid="stTextArea"] div {
  background-color: __INPUT__ !important; color: __TEXT__ !important; border-color: __BORDER__ !important; }
[data-testid="stTextInput"] > div, [data-testid="stSelectbox"] > div, [data-testid="stMultiSelect"] > div,
[data-testid="stNumberInput"] > div, [data-testid="stTextArea"] > div { border-radius: 12px !important; }
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] div, [data-testid="InputInstructions"] {
  background-color: transparent !important; }
.stApp input, .stApp textarea { color: __TEXT__ !important; -webkit-text-fill-color: __TEXT__; caret-color: __ACCENT__; }
.stApp input::placeholder { color: __MUTED__ !important; -webkit-text-fill-color: __MUTED__; }
[data-testid="stTextInput"] svg, [data-testid="stSelectbox"] svg { color: __MUTED__ !important; fill: __MUTED__; }
[data-testid="stTextInput"] button { background: transparent !important; color: __MUTED__ !important; }

/* ===== 7. DROPDOWN LISTS AND POP-UP MENUS (drawn outside the page, so no .stApp) ===== */
ul[role="listbox"], div[role="listbox"], [data-baseweb="menu"], [data-baseweb="popover"] > div {
  background-color: __CARD__ !important; border-radius: 12px; }
li[role="option"], [role="option"] { background-color: __CARD__ !important; color: __TEXT__ !important; }
li[role="option"]:hover, [role="option"][aria-selected="true"] { background-color: __CARD_HOVER__ !important; }
[role="option"] div, [role="option"] span { color: __TEXT__ !important; background-color: transparent !important; }
[data-testid="stPopoverBody"] { background: __CARD__ !important; border: 1px solid __BORDER__; border-radius: 16px; }
[data-testid="stPopoverBody"] p, [data-testid="stPopoverBody"] label, [data-testid="stPopoverBody"] span {
  color: __TEXT__ !important; }

/* ===== 8. FILE UPLOADER ===== */
[data-testid="stFileUploaderDropzone"] { background: __INPUT__; border: 1.5px dashed __BORDER_STRONG__;
  border-radius: 16px; transition: border-color 0.15s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: __ACCENT__; }
[data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small { color: __MUTED__; }
[data-testid="stFileUploaderFile"], [data-testid="stFileUploaderFile"] div {
  background-color: __CARD_HOVER__ !important; color: __TEXT__ !important; border-radius: 12px; }
[data-testid="stFileUploaderFile"] small, [data-testid="stFileUploaderFile"] span { color: __MUTED__ !important; }
[data-testid="stFileUploaderFile"] svg { color: __TEXT__ !important; }
[data-testid="stFileUploader"] section + div button, [data-testid="stFileUploaderDeleteBtn"] button {
  background: transparent !important; color: __MUTED__ !important; border: none !important; }

/* ===== 9. TABS (inside Tools) ===== */
.stTabs [role="tablist"] { gap: 6px; border-bottom: 1px solid __BORDER__; }
.stTabs [role="tab"] { background: transparent !important; padding: 10px 6px; }
.stTabs [role="tab"] p { color: __MUTED__ !important; font-weight: 600; font-size: 14px; }
.stTabs [role="tab"][aria-selected="true"] p { color: __TEXT__ !important; }
.stTabs [data-baseweb="tab-highlight"] { background: __GRADIENT__ !important; height: 3px; border-radius: 3px; }
.stTabs [data-baseweb="tab-border"] { background: __BORDER__ !important; }

/* ===== 10. TABLES ===== */
[data-testid="stTable"] table { width: 100%; border-collapse: separate; border-spacing: 0;
  background: __CARD__; border: 1px solid __BORDER__; border-radius: 16px; overflow: hidden; }
[data-testid="stTable"] thead th { background: __CARD_HOVER__; color: __MUTED__ !important; font-size: 12px;
  text-transform: uppercase; letter-spacing: 0.04em; font-weight: 700; padding: 12px 14px;
  border: none !important; border-bottom: 1px solid __BORDER__ !important; }
[data-testid="stTable"] tbody th { color: __TEXT__ !important; font-weight: 700; }
[data-testid="stTable"] td, [data-testid="stTable"] tbody th { color: __TEXT__; font-size: 14px; padding: 11px 14px;
  border: none !important; border-bottom: 1px solid __BORDER__ !important; }
[data-testid="stTable"] tbody tr:last-child td, [data-testid="stTable"] tbody tr:last-child th {
  border-bottom: none !important; }
[data-testid="stTable"] tbody tr:hover td, [data-testid="stTable"] tbody tr:hover th { background: __CARD_HOVER__; }

/* ===== 11. CODE BOXES, ALERTS, EXPANDERS, FORMS, TOASTS, CHART IMAGES ===== */
[data-testid="stCode"] pre { background: __INPUT__ !important; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stCode"] code { background: transparent !important; font-family: 'JetBrains Mono', monospace !important; font-size: 13.5px;
  color: __TEXT__ !important; }
[data-testid="stAlertContainer"] { background: __CARD__ !important; border: 1px solid __BORDER__;
  border-left: 4px solid #b79ad8; border-radius: 14px; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertContainer"] { border-left-color: #f6a964; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertContainer"] { border-left-color: #ef6a8a; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertContainer"] { border-left-color: #5ab5c9; }
[data-testid="stAlertContainer"] p { color: __TEXT__ !important; }
[data-testid="stExpander"] details { background: __CARD__; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stExpander"] summary { background: transparent !important; }
[data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span { color: __TEXT__ !important; }
[data-testid="stForm"] { background: __CARD__; border: 1px solid __BORDER__; border-radius: 20px;
  padding: 1.5rem 1.4rem; box-shadow: __SHADOW__; }
[data-testid="stToast"] { background: __CARD__ !important; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stToast"] p { color: __TEXT__ !important; }
[data-testid="stImage"] img, [data-testid="stImageContainer"] img { border-radius: 16px; border: 1px solid __BORDER__; }

/* ===== 12. TOP BAR, NAVIGATION AND SIDEBAR PIECES ===== */
.nav-spacer { height: 6px; }
.stApp button p { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.greeting { font-size: 28px; font-weight: 800; color: __TEXT__; letter-spacing: -0.02em; line-height: 1.2; }
.greeting span { background: __GRADIENT__; -webkit-background-clip: text; background-clip: text; color: transparent; }
.subtitle { color: __MUTED__; font-size: 14px; margin-top: 4px; }
.eyebrow { color: __MUTED__; font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  margin: 18px 0 8px 0; }
.brand { display: flex; align-items: center; gap: 10px; font-size: 20px; font-weight: 800; color: __TEXT__;
  margin-bottom: 6px; }
.brand svg { width: 36px; height: 36px; flex-shrink: 0; filter: drop-shadow(0 4px 12px rgba(244, 163, 189, 0.35)); }
.user-chip { display: flex; align-items: center; gap: 10px; padding: 10px; border-radius: 14px;
  background: __CARD__; border: 1px solid __BORDER__; margin-bottom: 10px; }
.avatar { width: 36px; height: 36px; border-radius: 50%; background: __GRADIENT__; color: __ON_GRADIENT__;
  display: flex; align-items: center; justify-content: center; font-weight: 800; }
.user-name { font-weight: 700; color: __TEXT__; font-size: 14px; }
.user-role { color: __MUTED__; font-size: 12px; }

/* ===== 13. STAT CARDS ===== */
.stat-card { position: relative; background: __CARD__; border: 1px solid __BORDER__; border-radius: 20px;
  padding: 18px 20px; box-shadow: __SHADOW__; overflow: hidden; margin-bottom: 12px; transition: transform 0.15s; }
.stat-card:hover { transform: translateY(-2px); }
.stat-card::before { content: ""; position: absolute; left: 0; top: 0; right: 0; height: 3px; background: __GRADIENT__; }
.stat-label { color: __MUTED__; font-size: 13px; font-weight: 600; }
.stat-value { color: __TEXT__; font-size: 30px; font-weight: 800; letter-spacing: -0.02em; margin-top: 4px; }
.stat-note { color: __MUTED__; font-size: 12px; margin-top: 2px; }

/* ===== 14. SWIPEABLE CAROUSELS (scroll-snap: swipe on touch, scroll sideways on a trackpad) ===== */
.carousel { display: flex; gap: 14px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 6px 6px 22px 6px; margin: 0 -6px;
  scrollbar-width: thin; scrollbar-color: __BORDER_STRONG__ transparent; }
.seq-card { flex: 0 0 270px; scroll-snap-align: start; background: __CARD__; border: 1px solid __BORDER__;
  border-radius: 20px; padding: 18px; box-shadow: __SHADOW__; transition: all 0.15s ease; }
.seq-card:hover { transform: translateY(-3px); border-color: __ACCENT__; }
.seq-id { font-weight: 800; font-size: 16px; color: __TEXT__; }
.seq-desc { color: __MUTED__; font-size: 13px; margin: 4px 0 12px 0; height: 36px; overflow: hidden; }
.pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700;
  background: __TAG__; color: __TEXT__; margin: 0 6px 6px 0; }
.pill-bad { background: rgba(239, 106, 138, 0.18); color: #ef6a8a; }
.comp-bar { display: flex; height: 8px; border-radius: 999px; overflow: hidden; margin-top: 8px; background: __BORDER__; }
.legend { color: __MUTED__; font-size: 12px; margin-top: 8px; }
.legend i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin: 0 4px 0 10px; }
.chart-slide { flex: 0 0 86%; scroll-snap-align: center; background: __CARD__; border: 1px solid __BORDER__;
  border-radius: 20px; padding: 14px; box-shadow: __SHADOW__; }
.chart-slide img { width: 100%; border-radius: 12px; }
.swipe-hint { color: __MUTED__; font-size: 13px; margin: 2px 0 8px 0; }

/* ===== 15. MOTIF HIGHLIGHT ===== */
.sequence-box { font-family: 'JetBrains Mono', monospace; font-size: 14px; line-height: 1.9; letter-spacing: 0.04em;
  word-break: break-all; background: __INPUT__; border: 1px solid __BORDER__; border-radius: 14px;
  padding: 14px 16px; color: __TEXT__; }
.motif-hit { background: __GRADIENT__; color: __ON_GRADIENT__; border-radius: 4px; font-weight: 700; }

/* ===== 16. LOGIN HERO AND DNA HELIX ANIMATION ===== */
.hero { text-align: center; padding-top: 10px; }
.hero-title { font-family: 'Instrument Serif', Georgia, serif; font-size: 58px; line-height: 1.02;
  color: __TEXT__; letter-spacing: -0.01em; }
.hero-title em { background: __GRADIENT__; -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero-sub { color: __MUTED__; font-size: 16px; max-width: 440px; margin: 12px auto 0 auto; }
.helix { position: relative; height: 300px; display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 4px; margin-top: 8px; transform: rotate(-18deg); }
.helix-small { height: 190px; }
.helix-glow { position: absolute; width: 230px; height: 230px; border-radius: 50%; filter: blur(50px);
  background: radial-gradient(circle, rgba(244,163,189,0.55), rgba(183,154,216,0.35) 45%, transparent 70%); }
.base-pair { position: relative; width: 140px; height: 12px; }
.dot { position: absolute; left: 50%; top: 0; width: 12px; height: 12px; margin-left: -6px; border-radius: 50%;
  animation: helix-swing 3.2s infinite; }
.dot-a { background: #f4a3bd; box-shadow: 0 0 12px rgba(244, 163, 189, 0.9); }
.dot-b { background: #b79ad8; box-shadow: 0 0 12px rgba(183, 154, 216, 0.9); }
.rung { position: absolute; left: 50%; top: 5px; width: 112px; height: 2px; margin-left: -56px; border-radius: 2px;
  background: linear-gradient(90deg, #f4a3bd, #ffc78f, #b79ad8); opacity: 0.55; animation: helix-rung 3.2s infinite; }

/* ===== 17. ANIMATIONS (CSS only, light) =====
   Each dot swings left-right like a sine wave. It grows when it passes
   in front and shrinks when it passes behind, which gives the 3D twist. */
@keyframes helix-swing {
  0%   { transform: translateX(-56px) scale(0.85); opacity: 0.75; z-index: 1; animation-timing-function: ease-in; }
  25%  { transform: translateX(0) scale(1.25); opacity: 1; z-index: 3; animation-timing-function: ease-out; }
  50%  { transform: translateX(56px) scale(0.85); opacity: 0.75; z-index: 1; animation-timing-function: ease-in; }
  75%  { transform: translateX(0) scale(0.55); opacity: 0.4; z-index: 0; animation-timing-function: ease-out; }
  100% { transform: translateX(-56px) scale(0.85); opacity: 0.75; z-index: 1; } }
@keyframes helix-rung {
  0%   { transform: scaleX(1); animation-timing-function: ease-in; }
  25%  { transform: scaleX(0.02); animation-timing-function: ease-out; }
  50%  { transform: scaleX(1); animation-timing-function: ease-in; }
  75%  { transform: scaleX(0.02); animation-timing-function: ease-out; }
  100% { transform: scaleX(1); } }
@keyframes fade-up { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.fade-up { animation: fade-up 0.45s ease both; }
</style>
"""

# Extra CSS used only on the login page: no sidebar there
LOGIN_PAGE_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: none !important; }
</style>
"""


def build_css(palette):
    """Fill the CSS template with the colours of the chosen mode."""
    css = CSS_TEMPLATE
    css = css.replace("__BACKGROUND__", palette["background"])
    css = css.replace("__GRADIENT__", MIAMI_GRADIENT)
    css = css.replace("__SIDEBAR__", palette["sidebar"])
    css = css.replace("__CARD_HOVER__", palette["card_hover"])
    css = css.replace("__CARD__", palette["card"])
    css = css.replace("__INPUT__", palette["input"])
    css = css.replace("__BORDER_STRONG__", palette["border_strong"])
    css = css.replace("__BORDER__", palette["border"])
    css = css.replace("__TEXT__", palette["text"])
    css = css.replace("__MUTED__", palette["muted"])
    css = css.replace("__ACCENT__", palette["accent"])
    css = css.replace("__RING__", palette["ring"])
    css = css.replace("__TAG__", palette["tag"])
    css = css.replace("__ON_GRADIENT__", palette["on_gradient"])
    css = css.replace("__SHADOW__", palette["shadow"])
    return css


# ---------------------------------------------------------------
# 3. MATPLOTLIB STYLE (used by every chart in charts.py)
# ---------------------------------------------------------------
def style_axes(figure, axes, palette, title, x_label, y_label):
    """Give a chart a clean look: card background, soft grid, no box around it."""
    figure.patch.set_facecolor(palette["chart_bg"])
    axes.set_facecolor(palette["chart_bg"])
    axes.set_title(title, color=palette["chart_text"], fontsize=13, fontweight="bold", loc="left", pad=12)
    axes.set_xlabel(x_label, color=palette["chart_muted"])
    axes.set_ylabel(y_label, color=palette["chart_muted"])
    axes.tick_params(colors=palette["chart_muted"], length=0)
    axes.spines["top"].set_visible(False)
    axes.spines["right"].set_visible(False)
    axes.spines["left"].set_color(palette["chart_grid"])
    axes.spines["bottom"].set_color(palette["chart_grid"])
    axes.grid(axis="y", color=palette["chart_grid"], linewidth=0.8)
    axes.set_axisbelow(True)                       # grid lines go behind the bars
    handles, labels = axes.get_legend_handles_labels()
    if len(labels) > 0:
        legend = axes.legend(frameon=False, fontsize=9)
        for text in legend.get_texts():
            text.set_color(palette["chart_text"])
    figure.tight_layout()
