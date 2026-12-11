"""
analysis.py
All the DNA analysis functions. Plain Python only: strings, lists, dicts and loops.
Every function expects a VALID uppercase DNA sequence (A, T, G, C).
"""

from fasta_parser import validate_sequence

# ---------------------------------------------------------------
# The standard genetic code: all 64 DNA codons -> amino acid letter.
# "*" means STOP.
# ---------------------------------------------------------------
GENETIC_CODE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W",
    "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R",
    "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}

# Base pairing rules: A pairs with T, G pairs with C
COMPLEMENT_PAIRS = {"A": "T", "T": "A", "G": "C", "C": "G"}

START_CODON = "ATG"
STOP_CODONS = ["TAA", "TAG", "TGA"]


def sequence_length(sequence):
    """Return the number of bases in the sequence."""
    return len(sequence)


def nucleotide_composition(sequence):
    """Count A, T, G, C and work out each one's percentage.

    Returns two dicts: counts and percents (percents rounded to 2 decimals).
    """
    counts = {"A": 0, "T": 0, "G": 0, "C": 0}
    for base in sequence:
        if base in counts:
            counts[base] += 1
    percents = {}
    total = len(sequence)
    for base in counts:
        if total == 0:
            percents[base] = 0.0
        else:
            percents[base] = round(counts[base] * 100 / total, 2)
    return counts, percents


def gc_at_content(sequence):
    """Return (gc_percent, at_percent), each rounded to 2 decimals."""
    counts, percents = nucleotide_composition(sequence)
    total = len(sequence)
    if total == 0:
        return 0.0, 0.0
    gc_percent = round((counts["G"] + counts["C"]) * 100 / total, 2)
    at_percent = round((counts["A"] + counts["T"]) * 100 / total, 2)
    return gc_percent, at_percent


def complement(sequence):
    """Swap every base for its partner: A<->T and G<->C."""
    complement_sequence = ""
    for base in sequence:
        complement_sequence += COMPLEMENT_PAIRS[base]
    return complement_sequence


def reverse_complement(sequence):
    """Complement the sequence, then reverse it (read the other strand 5' to 3')."""
    complement_sequence = complement(sequence)
    # [::-1] means "take the whole string, stepping backwards" = reversed
    return complement_sequence[::-1]


def transcribe(sequence):
    """DNA -> RNA: replace every T (thymine) with U (uracil)."""
    return sequence.replace("T", "U")


def translate(sequence):
    """DNA -> protein using reading frame 1 (start at base 1, step 3 bases).

    Returns (protein, leftover_bases). Leftover bases (when the length is
    not a multiple of 3) are ignored. Stop codons are shown as "*".
    """
    protein = ""
    leftover_bases = len(sequence) % 3
    for position in range(0, len(sequence) - leftover_bases, 3):
        codon = sequence[position:position + 3]
        protein += GENETIC_CODE[codon]
    return protein, leftover_bases


def find_start_stop_codons(sequence):
    """Find start (ATG) and stop (TAA/TAG/TGA) codons in reading frame 1.

    Returns (start_positions, stop_positions), 1-based.
    """
    start_positions = []
    stop_positions = []
    for position in range(0, len(sequence) - 2, 3):
        codon = sequence[position:position + 3]
        if codon == START_CODON:
            start_positions.append(position + 1)
        elif codon in STOP_CODONS:
            stop_positions.append(position + 1)
    return start_positions, stop_positions


def find_orf(sequence):
    """Very simple ORF finder: first ATG, then step 3 bases until a stop codon.

    Returns a dict {start, end, orf, protein} or None if no complete ORF.
    """
    start_index = sequence.find(START_CODON)          # -1 means "not found"
    if start_index == -1:
        return None
    for position in range(start_index, len(sequence) - 2, 3):
        codon = sequence[position:position + 3]
        if codon in STOP_CODONS:
            end_index = position + 3
            orf = sequence[start_index:end_index]
            protein, leftover = translate(orf)
            return {"start": start_index + 1, "end": end_index, "orf": orf, "protein": protein}
    return None


def find_motif(sequence, motif):
    """Find ALL positions (1-based) of a motif, including overlapping ones.

    We slide a window one base at a time, so overlaps are never skipped.
    Raises ValueError if the motif is empty or has letters other than A/T/G/C.
    """
    motif = motif.strip().upper()
    if motif == "":
        raise ValueError("Please type a motif to search for (for example GAATTC).")
    is_valid, bad_characters = validate_sequence(motif)
    if not is_valid:
        raise ValueError("A motif may only contain A, T, G and C. Not allowed: " + ", ".join(bad_characters))
    sequence = sequence.upper()
    positions = []
    motif_length = len(motif)
    for index in range(len(sequence) - motif_length + 1):
        if sequence[index:index + motif_length] == motif:
            positions.append(index + 1)
    return positions


def compare_sequences(sequence_a, sequence_b):
    """Simple comparison of two sequences (NOT an alignment).

    Compares base 1 with base 1, base 2 with base 2 ... up to the shorter length.
    Returns a dict with identity %, matches, length difference and GC difference.
    """
    compared_length = min(len(sequence_a), len(sequence_b))
    matches = 0
    for index in range(compared_length):
        if sequence_a[index] == sequence_b[index]:
            matches += 1
    identity_percent = 0.0
    if compared_length > 0:
        identity_percent = round(matches * 100 / compared_length, 2)
    gc_a, at_a = gc_at_content(sequence_a)
    gc_b, at_b = gc_at_content(sequence_b)
    return {"compared_length": compared_length, "matches": matches,
            "identity_percent": identity_percent,
            "length_difference": abs(len(sequence_a) - len(sequence_b)),
            "gc_difference": round(abs(gc_a - gc_b), 2)}


def match_line(sequence_a, sequence_b):
    """Build a line of '|' (same base) and '.' (different base) for display."""
    line = ""
    for index in range(min(len(sequence_a), len(sequence_b))):
        if sequence_a[index] == sequence_b[index]:
            line += "|"
        else:
            line += "."
    return line


def pairwise_identity_matrix(sequences):
    """Compare every sequence with every other one.

    Returns a list of lists (a table) of identity percentages.
    """
    matrix = []
    for sequence_a in sequences:
        row = []
        for sequence_b in sequences:
            result = compare_sequences(sequence_a, sequence_b)
            row.append(result["identity_percent"])
        matrix.append(row)
    return matrix


def average(values):
    """Return the average of a list of numbers, rounded to 2 decimals."""
    if len(values) == 0:
        return 0.0
    return round(sum(values) / len(values), 2)
