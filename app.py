"""
app.py
The Streamlit user interface. NO biology logic here: this file only
calls functions from fasta_parser, analysis, charts, report, auth,
components and theme, and shows their results on screen.

Run with:  python -m streamlit run app.py
"""

from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import analysis
import auth
import charts
import components
import report
import theme
from fasta_parser import read_fasta, add_validation, get_valid_records

APP_FOLDER = Path(__file__).parent

# set_page_config must be the first Streamlit command.
# page_icon = our own DNA logo picture (shown in the browser tab instead of an emoji)
st.set_page_config(page_title="Helix · FASTA Analyzer", page_icon=str(APP_FOLDER / "assets" / "logo.png"),
                   layout="wide", initial_sidebar_state="expanded")

SAMPLE_FILE = APP_FOLDER / "sample_data" / "sample.fasta"
FASTA_TYPES = ["fasta", "fa", "fna", "txt"]
PAGES = ["Overview", "Composition", "GC & AT", "Tools", "Motifs", "Compare", "Charts", "Export"]
PAGE_ICONS = {"Overview": ":material/dashboard:", "Composition": ":material/donut_small:",
              "GC & AT": ":material/percent:", "Tools": ":material/biotech:",
              "Motifs": ":material/search:", "Compare": ":material/compare_arrows:",
              "Charts": ":material/bar_chart:", "Export": ":material/download:"}
MOTIF_PRESETS = ["GAATTC", "TATAAA", "ATG", "TATA"]
NO_VALID_MESSAGE = "There are no valid sequences to analyse. See the notes on the Overview page."


# =================================================================
# 1. SESSION STATE (Streamlit's memory between clicks)
# =================================================================
def init_state():
    """Create the session-state keys the first time the app runs."""
    defaults = {"logged_in": False, "username": "", "dark_mode": True, "records": [],
                "file_name": "", "upload_key": "", "error": "", "toast": "",
                "motif": "GAATTC", "sequence_index": 0, "page": "Overview",
                "compare_selection": [0, 1]}
    for key in defaults:
        if key not in st.session_state:
            st.session_state[key] = defaults[key]


def count_text(number, word):
    """Return '1 sequence' or '5 sequences' (correct plural)."""
    if number == 1:
        return "1 " + word
    return str(number) + " " + word + "s"


def save_records(records, file_name, problems):
    """Validate the sequences and remember them in session state."""
    add_validation(records)
    st.session_state["records"] = records
    st.session_state["file_name"] = file_name
    st.session_state["error"] = " ".join(problems)
    st.session_state["sequence_index"] = 0
    st.session_state["compare_selection"] = [0, 1]          # first two sequences
    if len(records) > 0:
        st.session_state["toast"] = "Loaded " + count_text(len(records), "sequence") + " from " + file_name


def load_uploaded_files(uploaded_files):
    """Read every uploaded file and put all their sequences into ONE list."""
    all_records = []
    file_names = []
    problems = []
    for uploaded_file in uploaded_files:
        text = uploaded_file.getvalue().decode("utf-8-sig", errors="replace")
        try:
            all_records += read_fasta(text)
            file_names.append(uploaded_file.name)
        except ValueError as error:
            problems.append(uploaded_file.name + ": " + str(error))
    save_records(all_records, ", ".join(file_names), problems)


def load_sample():
    """Load the sample FASTA file that ships with the project."""
    records = read_fasta(SAMPLE_FILE.read_text(encoding="utf-8"))
    save_records(records, SAMPLE_FILE.name, [])


def handle_upload(uploaded_files):
    """Load the uploaded files once. Returns True if NEW files were loaded."""
    if uploaded_files is None or len(uploaded_files) == 0:
        return False
    upload_key = ""
    for uploaded_file in uploaded_files:
        upload_key += uploaded_file.name + str(uploaded_file.size) + ";"
    if upload_key == st.session_state["upload_key"]:
        return False                                  # same files as before: do nothing
    st.session_state["upload_key"] = upload_key
    load_uploaded_files(uploaded_files)
    return True


def show_pending_messages():
    """Show a small pop-up (toast) after loading, or an error box if loading failed."""
    if st.session_state["toast"] != "":
        st.toast(st.session_state["toast"], icon=":material/check_circle:")
        st.session_state["toast"] = ""
    if st.session_state["error"] != "":
        st.error(st.session_state["error"])


def make_labels(records):
    """Make unique labels like '1. SEQ001' for select boxes."""
    labels = []
    for number, record in enumerate(records, start=1):
        labels.append(str(number) + ". " + record["id"])
    return labels


def show_table(table, index_column):
    """Show a pandas table with one column as the row labels.
    astype(str) keeps numbers exactly as calculated (27.73, not 27.7300)."""
    st.table(table.set_index(index_column).astype(str))


def show_html(snippet):
    """Show an HTML snippet built in components.py."""
    st.markdown(snippet, unsafe_allow_html=True)


# =================================================================
# 2. LOGIN AND LOGOUT
# =================================================================
def log_in(username):
    """Remember that the user is signed in."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username.strip().lower()
    st.session_state["toast"] = "Welcome, " + username.strip().capitalize()


def log_out():
    """Forget the user and the loaded file, then go back to the login page."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["records"] = []
    st.session_state["file_name"] = ""
    st.session_state["upload_key"] = ""
    st.session_state["error"] = ""
    st.session_state["page"] = "Overview"
    st.rerun()


def dark_mode_toggle(widget_key):
    """A Dark mode switch. The choice is kept in session_state['dark_mode']."""
    dark_mode = st.toggle("Dark mode", value=st.session_state["dark_mode"], key=widget_key)
    st.session_state["dark_mode"] = dark_mode


def render_sign_in_form():
    """The 'Sign in' form."""
    with st.form("sign_in_form"):
        st.markdown("### Welcome back")
        st.caption("Sign in to continue to your workspace.")
        username = st.text_input("Username", placeholder="demo")
        password = st.text_input("Password", type="password", placeholder="Your password")
        submitted = st.form_submit_button("Sign in", type="primary", icon=":material/login:")
    st.caption("Demo account: username **demo**, password **dna123**")
    if submitted:
        if auth.check_login(username, password):
            log_in(username)
            st.rerun()
        else:
            st.error("Wrong username or password. Please try again.")


def render_register_form():
    """The 'Create account' form."""
    with st.form("register_form"):
        st.markdown("### Create an account")
        st.caption("It only takes a few seconds.")
        username = st.text_input("Choose a username")
        password = st.text_input("Choose a password", type="password")
        confirm = st.text_input("Repeat the password", type="password")
        submitted = st.form_submit_button("Create account", type="primary", icon=":material/person_add:")
    if submitted:
        success, message = auth.register_user(username, password, confirm)
        if success:
            st.success(message)
        else:
            st.error(message)


def render_login_page():
    """Login page: hero with the DNA animation on the left, forms on the right."""
    show_html(theme.LOGIN_PAGE_CSS)                   # no sidebar on this page
    brand_column, toggle_column = st.columns([5, 1], vertical_alignment="center")
    brand_column.markdown(components.brand_html(), unsafe_allow_html=True)
    with toggle_column:
        dark_mode_toggle("login_dark_mode")
    hero_column, form_column = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    hero_column.markdown(components.login_hero_html(), unsafe_allow_html=True)
    with form_column:
        sign_in_tab, register_tab = st.tabs(["Sign in", "Create account"])
        with sign_in_tab:
            render_sign_in_form()
        with register_tab:
            render_register_form()
    show_pending_messages()


# =================================================================
# 3. SIDEBAR AND TOP BAR
# =================================================================
def render_sidebar():
    """Sidebar: logo, file upload, sample file, account and log out."""
    with st.sidebar:
        show_html(components.brand_html())
        show_html('<div class="eyebrow">Data</div>')
        handle_upload(st.file_uploader("Upload FASTA files", type=FASTA_TYPES, key="sidebar_upload",
                                       accept_multiple_files=True))
        st.caption("Tip: select several files at once (hold Ctrl) to compare sequences from different files.")
        if st.button("Use sample file", key="sidebar_sample", icon=":material/science:"):
            load_sample()
        if st.session_state["file_name"] != "":
            st.caption("Current file: " + st.session_state["file_name"])
        show_html('<div class="eyebrow">Account</div>')
        show_html(components.user_chip_html(st.session_state["username"]))
        if st.button("Log out", key="sidebar_logout", icon=":material/logout:"):
            log_out()


def time_greeting():
    """Return 'Good morning', 'Good afternoon' or 'Good evening'."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    if hour < 18:
        return "Good afternoon"
    return "Good evening"


def render_top_bar(records):
    """Greeting on the left; account menu (dark mode + log out) on the right."""
    subtitle = "No file loaded yet. Add a FASTA file to begin."
    if len(records) > 0:
        valid_count = len(get_valid_records(records))
        subtitle = (st.session_state["file_name"] + "  ·  " + count_text(len(records), "sequence")
                    + "  ·  " + str(valid_count) + " valid")
    greeting_column, account_column = st.columns([5, 1.3], vertical_alignment="center")
    greeting_column.markdown(components.greeting_html(time_greeting(), st.session_state["username"], subtitle),
                             unsafe_allow_html=True)
    with account_column:
        with st.popover(":material/account_circle: " + st.session_state["username"].capitalize()):
            show_html(components.user_chip_html(st.session_state["username"]))
            dark_mode_toggle("account_dark_mode")
            if st.button("Log out", key="popover_logout", icon=":material/logout:"):
                log_out()


def render_empty_state():
    """Shown after login when no file is loaded yet."""
    helix_column, text_column = st.columns([1, 1.3], gap="large", vertical_alignment="center")
    helix_column.markdown(components.dna_helix_html(rows=11, small=True), unsafe_allow_html=True)
    with text_column:
        st.markdown("## Start with a FASTA file")
        st.markdown("Upload one or more DNA FASTA files, or try the sample file "
                    "to see every feature in action.")
        if handle_upload(st.file_uploader("Upload FASTA files", type=FASTA_TYPES, key="main_upload",
                                          accept_multiple_files=True)):
            st.rerun()
        if st.button("Use the sample file", key="main_sample", type="primary", icon=":material/science:"):
            load_sample()
            st.rerun()


def go_to_page(page_name):
    """Called when a navigation button is clicked: remember the new page."""
    st.session_state["page"] = page_name


def render_navigation():
    """A row of buttons, one per page. The current page is the coloured (primary) one."""
    columns = st.columns(len(PAGES), gap="small")
    for number in range(len(PAGES)):
        page_name = PAGES[number]
        button_type = "secondary"
        if page_name == st.session_state["page"]:
            button_type = "primary"
        columns[number].button(page_name, key="nav_" + str(number), type=button_type,
                               icon=PAGE_ICONS[page_name], on_click=go_to_page, args=(page_name,))
    return st.session_state["page"]


# =================================================================
# 4. OVERVIEW PAGE
# =================================================================
def page_overview(records, valid_records):
    """Four statistic cards, swipeable sequence cards and validation notes."""
    lengths = []
    gc_values = []
    for record in valid_records:
        lengths.append(analysis.sequence_length(record["sequence"]))
        gc_values.append(analysis.gc_at_content(record["sequence"])[0])
    excluded = len(records) - len(valid_records)
    cards = [("Sequences", len(records), str(len(valid_records)) + " valid · " + str(excluded) + " excluded"),
             ("Total bases", sum(lengths), "valid sequences only"),
             ("Average length", str(analysis.average(lengths)) + " bp", "valid sequences only"),
             ("Average GC", str(analysis.average(gc_values)) + "%", "valid sequences only")]
    columns = st.columns(4)
    for number in range(4):
        label, value, note = cards[number]
        columns[number].markdown(components.stat_card_html(label, value, note), unsafe_allow_html=True)
    st.markdown("### Sequences")
    show_html('<div class="swipe-hint">Swipe or scroll sideways to browse all sequences →</div>')
    sequence_cards = []
    for record in records:
        sequence_cards.append(sequence_card(record))
    show_html(components.carousel_html(sequence_cards) + components.legend_html())
    show_validation_notes(records)


def sequence_card(record):
    """Work out the numbers for one sequence and build its card."""
    length = analysis.sequence_length(record["sequence"])
    if not record["is_valid"]:
        return components.sequence_card_html(record, length, 0, None)
    counts, percents = analysis.nucleotide_composition(record["sequence"])
    gc_percent, at_percent = analysis.gc_at_content(record["sequence"])
    return components.sequence_card_html(record, length, gc_percent, percents)


def show_validation_notes(records):
    """A warning for every invalid sequence."""
    for record in records:
        if record["is_valid"]:
            continue
        if len(record["bad_characters"]) == 0:
            st.warning(record["id"] + " is empty, so it is excluded from all calculations.")
        else:
            st.warning(record["id"] + " contains characters that are not A, T, G or C ("
                       + ", ".join(record["bad_characters"]) + "), so it is excluded from all calculations.")


# =================================================================
# 5. COMPOSITION AND GC & AT PAGES
# =================================================================
def get_names_and_percents(valid_records):
    """Collect sequence IDs and their composition percentages for the charts."""
    names = []
    percents_list = []
    for record in valid_records:
        names.append(record["id"])
        percents_list.append(analysis.nucleotide_composition(record["sequence"])[1])
    return names, percents_list


def get_gc_at_lists(valid_records):
    """Return three lists: names, GC% values and AT% values."""
    names = []
    gc_values = []
    at_values = []
    for record in valid_records:
        gc_percent, at_percent = analysis.gc_at_content(record["sequence"])
        names.append(record["id"])
        gc_values.append(gc_percent)
        at_values.append(at_percent)
    return names, gc_values, at_values


def show_figure(figure, container=None):
    """Show a matplotlib figure (in a column if one is given), then close it to free memory."""
    if container is None:
        container = st
    container.pyplot(figure)
    plt.close(figure)


def page_composition(valid_records, palette):
    """Table of A/T/G/C counts and percentages, plus the grouped bar chart."""
    st.markdown("### Nucleotide composition")
    table = report.build_summary_table(valid_records, st.session_state["file_name"], st.session_state["motif"])
    columns = ["ID", "Length", "A count", "T count", "G count", "C count", "A %", "T %", "G %", "C %"]
    show_table(table[columns], "ID")
    names, percents_list = get_names_and_percents(valid_records)
    show_figure(charts.nucleotide_composition_chart(names, percents_list, palette))


def page_gc_at(valid_records, palette):
    """GC% and AT% table plus two comparison charts."""
    st.markdown("### GC and AT content")
    names, gc_values, at_values = get_gc_at_lists(valid_records)
    rows = []
    for number in range(len(names)):
        rows.append({"ID": names[number], "GC %": gc_values[number], "AT %": at_values[number]})
    show_table(pd.DataFrame(rows), "ID")
    st.info("G–C pairs are held by 3 hydrogen bonds and A–T pairs by 2, "
            "so GC-rich DNA is more stable and melts at a higher temperature.", icon=":material/lightbulb:")
    left_column, right_column = st.columns(2)
    show_figure(charts.gc_content_chart(names, gc_values, palette), left_column)
    show_figure(charts.at_content_chart(names, at_values, palette), right_column)


# =================================================================
# 6. SEQUENCE TOOLS PAGE
# =================================================================
def choose_sequence(records):
    """Select box plus Previous / Next buttons. Returns the chosen record."""
    labels = make_labels(records)
    index = st.session_state["sequence_index"]
    if index >= len(records):
        index = 0
    select_column, previous_column, next_column = st.columns([4, 1, 1], vertical_alignment="bottom")
    with previous_column:
        if st.button("Previous", key="previous_sequence", icon=":material/chevron_left:"):
            st.session_state["sequence_index"] = (index - 1) % len(records)   # % wraps around
            st.rerun()
    with next_column:
        if st.button("Next", key="next_sequence", icon=":material/chevron_right:"):
            st.session_state["sequence_index"] = (index + 1) % len(records)
            st.rerun()
    choice = select_column.selectbox("Sequence", labels, index=index)
    st.session_state["sequence_index"] = labels.index(choice)
    return records[labels.index(choice)]


def page_sequence_tools(records):
    """Complement, reverse complement, RNA, protein and codons for one sequence."""
    st.markdown("### Sequence tools")
    record = choose_sequence(records)
    if not record["is_valid"]:
        st.warning(record["id"] + " is invalid (not A, T, G, C: " + ", ".join(record["bad_characters"])
                   + "). Choose another sequence.")
        return
    sequence = record["sequence"]
    st.caption("Original DNA, 5' → 3' · " + str(len(sequence)) + " bp")
    st.code(sequence, language=None, wrap_lines=True)
    tabs = st.tabs(["Complement", "Reverse complement", "RNA", "Protein", "Start & stop codons"])
    tabs[0].code(analysis.complement(sequence), language=None, wrap_lines=True)
    tabs[1].code(analysis.reverse_complement(sequence), language=None, wrap_lines=True)
    tabs[2].code(analysis.transcribe(sequence), language=None, wrap_lines=True)
    with tabs[3]:
        show_translation(sequence)
    with tabs[4]:
        show_codons(sequence)


def show_translation(sequence):
    """Show the protein (frame 1) and a note about leftover bases."""
    protein, leftover_bases = analysis.translate(sequence)
    st.caption("Reading frame 1 · * marks a stop codon")
    st.code(protein, language=None, wrap_lines=True)
    if leftover_bases > 0:
        st.info("The length (" + str(len(sequence)) + ") is not a multiple of 3, so the last "
                + str(leftover_bases) + " base(s) were not translated.", icon=":material/info:")


def positions_text(positions):
    """Turn [1, 31] into '1, 31', or 'None found' for an empty list."""
    if len(positions) == 0:
        return "None found"
    text_list = []
    for position in positions:
        text_list.append(str(position))
    return ", ".join(text_list)


def show_codons(sequence):
    """Show start/stop codon positions and the simple ORF."""
    start_positions, stop_positions = analysis.find_start_stop_codons(sequence)
    left_column, right_column = st.columns(2)
    left_column.markdown(components.stat_card_html("Start codons (ATG) · frame 1",
                         len(start_positions), "at " + positions_text(start_positions)), unsafe_allow_html=True)
    right_column.markdown(components.stat_card_html("Stop codons (TAA, TAG, TGA) · frame 1",
                          len(stop_positions), "at " + positions_text(stop_positions)), unsafe_allow_html=True)
    orf = analysis.find_orf(sequence)
    if orf is None:
        st.info("No open reading frame found (no ATG followed by an in-frame stop codon).")
    else:
        st.success("Open reading frame from base " + str(orf["start"]) + " to " + str(orf["end"])
                   + " (" + str(len(orf["orf"])) + " bp). Protein: " + orf["protein"])


# =================================================================
# 7. MOTIF SEARCH PAGE
# =================================================================
def set_motif(motif):
    """Called when a quick-pick button is clicked: put that motif in the text box."""
    st.session_state["motif_input"] = motif


def motif_input():
    """Motif text box plus quick-pick buttons. Returns the motif typed by the user."""
    if "motif_input" not in st.session_state:
        st.session_state["motif_input"] = st.session_state["motif"]
    motif = st.text_input("Motif (A, T, G, C only)", key="motif_input", placeholder="e.g. GAATTC")
    st.caption("Quick picks")
    preset_columns = st.columns(len(MOTIF_PRESETS) + 2)       # extra empty columns keep buttons small
    for number in range(len(MOTIF_PRESETS)):
        preset = MOTIF_PRESETS[number]
        preset_columns[number].button(preset, key="preset_" + preset, on_click=set_motif, args=(preset,))
    st.session_state["motif"] = motif                  # remembered for the Export page
    return motif


def page_motif_search(valid_records):
    """Find the motif in every valid sequence and highlight the hits."""
    st.markdown("### Motif search")
    motif = motif_input()
    results = []
    try:
        for record in valid_records:
            results.append(analysis.find_motif(record["sequence"], motif))
    except ValueError as error:
        st.warning(str(error))
        return
    rows = []
    total_hits = 0
    for number in range(len(valid_records)):
        total_hits += len(results[number])
        rows.append({"ID": valid_records[number]["id"], "Hits": len(results[number]),
                     "Positions (1-based)": positions_text(results[number])})
    show_html(components.stat_card_html("Total hits for " + motif.strip().upper(), total_hits,
                                        "overlapping matches included"))
    show_table(pd.DataFrame(rows), "ID")
    labels = make_labels(valid_records)
    choice = st.selectbox("Highlight hits in", labels)
    chosen = labels.index(choice)
    show_html(components.highlight_motif_html(valid_records[chosen]["sequence"], results[chosen],
                                              len(motif.strip())))


# =================================================================
# 8. COMPARE PAGE
# =================================================================
def toggle_compare(index):
    """Called when a sequence button is clicked: select it, or unselect it if already selected."""
    selection = st.session_state["compare_selection"]
    if index in selection:
        selection.remove(index)
    else:
        selection.append(index)


def choose_compare_sequences(valid_records):
    """One button per sequence. Selected ones are coloured. Returns the chosen records."""
    st.caption("Tap sequences to select or unselect them")
    selection = st.session_state["compare_selection"]
    columns = st.columns(4)
    for index in range(len(valid_records)):
        button_type = "secondary"
        icon = ":material/add:"
        if index in selection:
            button_type = "primary"
            icon = ":material/check:"
        columns[index % 4].button(valid_records[index]["id"], key="compare_" + str(index), type=button_type,
                                  icon=icon, on_click=toggle_compare, args=(index,))
    chosen_records = []
    for index in sorted(selection):
        if index < len(valid_records):
            chosen_records.append(valid_records[index])
    return chosen_records


def page_compare(valid_records, palette):
    """Pick 2+ sequences; see identity, differences and a heatmap."""
    st.markdown("### Compare sequences")
    st.caption("A simple position-by-position comparison (base 1 vs base 1, base 2 vs base 2 …). "
               "This is NOT a full alignment: no gaps are inserted.")
    if len(valid_records) < 2:
        st.info("Comparing needs at least 2 valid sequences, but your data has "
                + count_text(len(valid_records), "valid sequence") + ". Upload a FASTA file with several "
                "sequences, or select several files at once in the uploader (hold Ctrl while clicking).",
                icon=":material/info:")
        return
    chosen_records = choose_compare_sequences(valid_records)
    if len(chosen_records) < 2:
        st.warning("Please select at least 2 sequences to compare.")
        return
    if len(chosen_records) == 2:
        show_pair_cards(chosen_records[0], chosen_records[1])
        show_match_line(chosen_records[0], chosen_records[1])
    else:
        show_pair_table(chosen_records)
        show_heatmap(chosen_records, palette, "compare")


def show_pair_cards(record_a, record_b):
    """Four statistic cards for one pair of sequences."""
    result = analysis.compare_sequences(record_a["sequence"], record_b["sequence"])
    cards = [("Identity", str(result["identity_percent"]) + "%", "over " + str(result["compared_length"]) + " bases"),
             ("Matching bases", result["matches"], "same base, same position"),
             ("Length difference", str(result["length_difference"]) + " bp", "between the two"),
             ("GC difference", str(result["gc_difference"]) + "%", "between the two")]
    columns = st.columns(4)
    for number in range(4):
        label, value, note = cards[number]
        columns[number].markdown(components.stat_card_html(label, value, note), unsafe_allow_html=True)


def show_pair_table(chosen_records):
    """Table with one row for every pair of chosen sequences."""
    rows = []
    for first in range(len(chosen_records)):
        for second in range(first + 1, len(chosen_records)):
            record_a = chosen_records[first]
            record_b = chosen_records[second]
            result = analysis.compare_sequences(record_a["sequence"], record_b["sequence"])
            rows.append({"Pair": record_a["id"] + " vs " + record_b["id"],
                         "Identity %": result["identity_percent"], "Matches": result["matches"],
                         "Length diff": result["length_difference"], "GC diff": result["gc_difference"]})
    show_table(pd.DataFrame(rows), "Pair")


def show_match_line(record_a, record_b):
    """Show the two sequences on top of each other with | for matches."""
    line = analysis.match_line(record_a["sequence"], record_b["sequence"])
    text = ""
    for start in range(0, len(line), 60):
        text += record_a["id"].ljust(8) + " " + record_a["sequence"][start:start + 60] + "\n"
        text += " " * 9 + line[start:start + 60] + "\n"
        text += record_b["id"].ljust(8) + " " + record_b["sequence"][start:start + 60] + "\n\n"
    st.caption("Match view:  |  = same base,  .  = different base")
    st.code(text, language=None)


def show_heatmap(records, palette, key_prefix):
    """Draw the pairwise identity heatmap and offer it as PNG."""
    names = []
    sequences = []
    for record in records:
        names.append(record["id"])
        sequences.append(record["sequence"])
    figure = charts.identity_heatmap(names, analysis.pairwise_identity_matrix(sequences), palette)
    png_bytes = charts.figure_to_png(figure)
    show_figure(figure)
    st.download_button("Download heatmap (PNG)", png_bytes, "identity_heatmap.png", "image/png",
                       key=key_prefix + "_heatmap_png", icon=":material/download:")


# =================================================================
# 9. CHARTS AND EXPORT PAGES
# =================================================================
def build_all_charts(valid_records, palette):
    """Build every chart as PNG. Returns a list of (title, file name, png bytes)."""
    names, percents_list = get_names_and_percents(valid_records)
    names, gc_values, at_values = get_gc_at_lists(valid_records)
    lengths = []
    sequences = []
    for record in valid_records:
        lengths.append(analysis.sequence_length(record["sequence"]))
        sequences.append(record["sequence"])
    figures = [("Nucleotide composition", "composition_chart.png",
                charts.nucleotide_composition_chart(names, percents_list, palette)),
               ("GC content", "gc_content_chart.png", charts.gc_content_chart(names, gc_values, palette)),
               ("AT content", "at_content_chart.png", charts.at_content_chart(names, at_values, palette)),
               ("Length distribution", "length_chart.png", charts.length_distribution_chart(names, lengths, palette))]
    if len(valid_records) >= 2:
        matrix = analysis.pairwise_identity_matrix(sequences)
        figures.append(("Pairwise identity", "identity_heatmap.png", charts.identity_heatmap(names, matrix, palette)))
    results = []
    for title, file_name, figure in figures:
        results.append((title, file_name, charts.figure_to_png(figure)))
        plt.close(figure)
    return results


def chart_download_buttons(all_charts, key_prefix):
    """One small download button per chart, side by side."""
    columns = st.columns(len(all_charts))
    for number in range(len(all_charts)):
        title, file_name, png_bytes = all_charts[number]
        columns[number].download_button(title, png_bytes, file_name, "image/png",
                                        key=key_prefix + file_name, icon=":material/image:")


def page_charts(valid_records, palette):
    """All charts in a swipeable carousel, plus PNG downloads."""
    st.markdown("### Charts")
    show_html('<div class="swipe-hint">Swipe or scroll sideways to see every chart →</div>')
    all_charts = build_all_charts(valid_records, palette)
    slides = []
    for title, file_name, png_bytes in all_charts:
        slides.append(components.chart_slide_html(title, png_bytes))
    show_html(components.carousel_html(slides))
    st.caption("Download a chart as PNG")
    chart_download_buttons(all_charts, "charts_")


def page_export(records, valid_records, palette):
    """Download the CSV, the text report and every chart."""
    st.markdown("### Export")
    file_name = st.session_state["file_name"]
    motif = st.session_state["motif"]
    csv_text = report.build_csv(records, file_name, motif)
    text_report = report.build_text_report(records, valid_records, file_name, motif)
    csv_column, text_column = st.columns(2)
    with csv_column:
        show_html(components.stat_card_html("CSV table", len(records), "one row per sequence, opens in Excel"))
        st.download_button("Download CSV", csv_text, "fasta_results.csv", "text/csv", key="csv_download",
                           type="primary", icon=":material/table_view:")
    with text_column:
        show_html(components.stat_card_html("Text report", "6", "sections, as listed in the project brief"))
        st.download_button("Download report (TXT)", text_report, "fasta_report.txt", "text/plain",
                           key="txt_download", type="primary", icon=":material/description:")
    st.caption("The motif used in the export is " + motif.strip().upper() + " (change it on the Motifs page).")
    with st.expander("Preview the text report"):
        st.code(text_report, language=None)
    st.markdown("### Chart images")
    chart_download_buttons(build_all_charts(valid_records, palette), "export_")


# =================================================================
# 10. MAIN: runs from top to bottom on every click
# =================================================================
def render_dashboard():
    """Everything the user sees after signing in."""
    render_sidebar()
    records = st.session_state["records"]
    render_top_bar(records)
    show_pending_messages()
    if len(records) == 0:
        render_empty_state()
        return
    palette = theme.get_palette(st.session_state["dark_mode"])
    valid_records = get_valid_records(records)
    page = render_navigation()
    if page == "Overview":
        page_overview(records, valid_records)
    elif page == "Tools":
        page_sequence_tools(records)
    elif len(valid_records) == 0:
        st.warning(NO_VALID_MESSAGE)
    elif page == "Composition":
        page_composition(valid_records, palette)
    elif page == "GC & AT":
        page_gc_at(valid_records, palette)
    elif page == "Motifs":
        page_motif_search(valid_records)
    elif page == "Compare":
        page_compare(valid_records, palette)
    elif page == "Charts":
        page_charts(valid_records, palette)
    else:
        page_export(records, valid_records, palette)


def main():
    """Show the login page or the dashboard, then apply the colours."""
    init_state()
    if st.session_state["logged_in"]:
        render_dashboard()
    else:
        render_login_page()
    palette = theme.get_palette(st.session_state["dark_mode"])
    show_html(theme.build_css(palette))


main()
