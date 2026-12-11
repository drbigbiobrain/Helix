"""
report.py
Builds the two export files:
  - build_csv()         -> one row per sequence (for Excel)
  - build_text_report() -> the full summary report the project PDF asks for
"""

from datetime import datetime

import pandas as pd

from analysis import (sequence_length, nucleotide_composition, gc_at_content,
                      transcribe, translate, find_motif)

# The column order of the CSV file
CSV_COLUMNS = ["File name", "ID", "Description", "Length",
               "A count", "T count", "G count", "C count",
               "A %", "T %", "G %", "C %", "GC %", "AT %",
               "Motif", "Motif hits", "Valid", "Invalid characters"]


def count_motif_hits(sequence, motif):
    """Return how many times the motif occurs, or "N/A" if the motif is invalid."""
    try:
        return len(find_motif(sequence, motif))
    except ValueError:
        return "N/A"


def summarize_record(record, file_name, motif):
    """Build one CSV/table row (a dict) for one sequence."""
    sequence = record["sequence"]
    row = {}
    for column in CSV_COLUMNS:
        row[column] = ""                       # start with empty cells (keeps numbers as whole numbers)
    row["File name"] = file_name
    row["ID"] = record["id"]
    row["Description"] = record["description"]
    row["Length"] = sequence_length(sequence)
    row["Motif"] = motif.strip().upper()
    row["Valid"] = "Yes"
    if not record["is_valid"]:
        row["Valid"] = "No"
        row["Invalid characters"] = " ".join(record["bad_characters"])
        return row                             # invalid: no calculations
    counts, percents = nucleotide_composition(sequence)
    for base in ["A", "T", "G", "C"]:
        row[base + " count"] = counts[base]
        row[base + " %"] = percents[base]
    row["GC %"], row["AT %"] = gc_at_content(sequence)
    row["Motif hits"] = count_motif_hits(sequence, motif)
    return row


def build_summary_table(records, file_name, motif):
    """Return a pandas DataFrame with one row per sequence."""
    rows = []
    for record in records:
        rows.append(summarize_record(record, file_name, motif))
    return pd.DataFrame(rows, columns=CSV_COLUMNS)


def build_csv(records, file_name, motif):
    """Return the CSV file contents as text."""
    table = build_summary_table(records, file_name, motif)
    return table.to_csv(index=False)


# ---------------------------------------------------------------
# TEXT REPORT: built section by section
# ---------------------------------------------------------------
def wrap_sequence(sequence, width=60):
    """Split a long sequence into lines of 60 characters (like FASTA)."""
    lines = []
    for start in range(0, len(sequence), width):
        lines.append("    " + sequence[start:start + width])
    return "\n".join(lines)


def text_bar(value, maximum):
    """Draw a simple text bar like ##########, 30 characters at the maximum."""
    if maximum == 0:
        return ""
    return "#" * int(round(value * 30 / maximum))


def report_header(records, valid_records, file_name):
    """Section 1: file name, date and number of sequences."""
    lines = ["=" * 64, "FASTA SEQUENCE ANALYZER - SUMMARY REPORT", "=" * 64,
             "Generated        : " + datetime.now().strftime("%Y-%m-%d %H:%M"),
             "FASTA file name  : " + file_name,
             "Number of sequences : " + str(len(records)),
             "Valid sequences     : " + str(len(valid_records)),
             "Invalid sequences   : " + str(len(records) - len(valid_records)), ""]
    return lines


def report_identifiers(records):
    """Section 2: list of identifiers and descriptions."""
    lines = ["-- SEQUENCE IDENTIFIERS --"]
    for number, record in enumerate(records, start=1):
        status = "INVALID (excluded)"
        if record["is_valid"]:
            status = "valid"
        lines.append(str(number) + ". " + record["id"] + "  " + record["description"] + "  [" + status + "]")
    lines.append("")
    return lines


def report_composition(valid_records):
    """Section 3: length, composition, GC and AT for each valid sequence."""
    lines = ["-- LENGTH, NUCLEOTIDE COMPOSITION, GC AND AT CONTENT --"]
    for record in valid_records:
        counts, percents = nucleotide_composition(record["sequence"])
        gc_percent, at_percent = gc_at_content(record["sequence"])
        lines.append(record["id"] + "  length = " + str(sequence_length(record["sequence"])) + " bp")
        for base in ["A", "T", "G", "C"]:
            lines.append("    " + base + ": " + str(counts[base]) + " (" + str(percents[base]) + "%)")
        lines.append("    GC content: " + str(gc_percent) + "%   AT content: " + str(at_percent) + "%")
    lines.append("")
    return lines


def report_motifs(valid_records, motif):
    """Section 4: motif search results."""
    lines = ["-- MOTIF ANALYSIS (motif: " + motif.strip().upper() + ") --"]
    for record in valid_records:
        try:
            positions = find_motif(record["sequence"], motif)
            lines.append(record["id"] + ": " + str(len(positions)) + " hit(s) at positions " + str(positions))
        except ValueError as error:
            lines.append("Motif search skipped: " + str(error))
            break
    lines.append("")
    return lines


def report_rna_protein(valid_records):
    """Section 5: transcribed (RNA) and translated (protein) sequences."""
    lines = ["-- TRANSCRIBED (RNA) AND TRANSLATED (PROTEIN, frame 1) SEQUENCES --"]
    for record in valid_records:
        protein, leftover_bases = translate(record["sequence"])
        lines.append(record["id"] + " RNA:")
        lines.append(wrap_sequence(transcribe(record["sequence"])))
        lines.append(record["id"] + " Protein (* = stop):")
        lines.append(wrap_sequence(protein))
        if leftover_bases > 0:
            lines.append("    Note: " + str(leftover_bases) + " leftover base(s) at the end were not translated.")
    lines.append("")
    return lines


def report_text_charts(valid_records):
    """Section 6: summary visualisations drawn with # characters."""
    lines = ["-- SUMMARY VISUALIZATIONS --", "GC content (%):"]
    for record in valid_records:
        gc_percent, at_percent = gc_at_content(record["sequence"])
        lines.append("  " + record["id"].ljust(12) + text_bar(gc_percent, 100) + " " + str(gc_percent))
    lines.append("AT content (%):")
    for record in valid_records:
        gc_percent, at_percent = gc_at_content(record["sequence"])
        lines.append("  " + record["id"].ljust(12) + text_bar(at_percent, 100) + " " + str(at_percent))
    lines.append("(Full colour charts can be downloaded as PNG files from the app.)")
    return lines


def build_text_report(records, valid_records, file_name, motif):
    """Join all the sections into one text report."""
    lines = report_header(records, valid_records, file_name)
    lines += report_identifiers(records)
    lines += report_composition(valid_records)
    lines += report_motifs(valid_records, motif)
    lines += report_rna_protein(valid_records)
    lines += report_text_charts(valid_records)
    return "\n".join(lines)
