# Helix: Python-Based FASTA Sequence Analyzer

An MPL class project: a Streamlit web app that reads a FASTA file with multiple DNA sequences, then analyses, compares, charts and exports them. All the biology is written in plain Python, with no Biopython.

## Folder tree

```
fasta_analyzer/
  app.py                 Streamlit UI only: login page, sidebar, top bar, 8 pages
  auth.py                simple login / create account (users.json, hashed passwords)
  components.py          HTML pieces: DNA helix animation, cards, swipeable carousels
  fasta_parser.py        read_fasta(), validate_sequence() + helpers
  analysis.py            all DNA analysis functions + the 64-codon genetic code
  charts.py              4 required charts + pairwise identity heatmap
  report.py              build_csv(), build_text_report()
  theme.py               Miami Sunset colours (dark + light), the CSS, chart style
  sample_data/
    sample.fasta         5 demo sequences
  assets/
    logo.png             DNA logo shown in the browser tab
  .streamlit/
    config.toml          base colours for Streamlit's own widgets
  requirements.txt
  README.md
  VIVA_GUIDE.md          requirement table, program flow, viva Q&A, demo script
```

`users.json` is created automatically the first time someone signs in.

**Deploying on Streamlit Community Cloud:** upload the whole folder to GitHub, including the `.streamlit` folder (it holds `config.toml`) and the `assets` folder (it holds the tab icon). On Windows, a folder starting with a dot can be skipped by some upload tools, so check that it is on GitHub.

## How to run (Windows, VS Code terminal)

```
cd fasta_analyzer
& "C:\Users\<you>\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m pip install -r requirements.txt
& "C:\Users\<you>\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m streamlit run app.py
```

If `python` works on your PC, the shorter version is:

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Don't use VS Code's ▶ Run button. It runs `python app.py`, which does not start a Streamlit app.

**Demo login:** username `demo`, password `dna123`.

## Choices I made (where the brief was open)

| Topic | Choice |
|---|---|
| Design | Only the Miami Sunset theme, in a dark and a light mode (switch in the account menu, top right). Fonts: Plus Jakarta Sans for text, Instrument Serif for the login headline, JetBrains Mono for sequences. |
| Login | A simple demo login. Passwords are stored as SHA-256 hashes in `users.json`, never as plain text. This is for teaching, not real security. |
| Navigation | A row of buttons, one per page; the current page is the coloured one. Only the chosen page is drawn, so the app stays fast. Plain buttons are used because newer Streamlit versions draw pill and multi-select widgets in their own colours, which broke the light theme. |
| Several files | The uploader accepts several files at once. All their sequences are joined into one list, so you can compare sequences from different files. A file that is not FASTA is reported by name, and the other files still load. |
| Compare selection | Tap a sequence button to select or unselect it (selected = coloured with a ✓). |
| "Swipe" | The sequence cards and the charts sit in horizontal carousels made with CSS scroll-snap. You can swipe them on a touch screen or scroll sideways on a trackpad. The Tools page also has Previous / Next buttons. |
| Sidebar bug | The old CSS hid Streamlit's whole toolbar, which also hid the button that re-opens the sidebar. Now only the menu and deploy button are hidden. Log out and Dark mode also sit in the top-right account menu, so you can use them even if the sidebar is closed. |
| Invalid letters | Only A, T, G, C are valid. N and other IUPAC codes are flagged as invalid, as the brief asks. |
| Translation | Uses frame 1 and keeps going after stop codons. Each stop codon shows as `*`. |
| ORF finder (bonus) | Starts at the first ATG anywhere in the sequence and reads in steps of 3 until the first stop codon. |
| Length distribution | One bar per sequence plus a dashed average line. With only a few sequences, a histogram would show almost nothing. |
| Requirement 6 | Uses two functions, `complement()` and `reverse_complement()`, because the brief's file plan names both. |
