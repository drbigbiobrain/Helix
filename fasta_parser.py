"""
fasta_parser.py
Reads FASTA text and checks that each DNA sequence is valid.

A FASTA file looks like this:
    >SEQ001 some description
    ATGCGTAC...
    GGCTA...
Every record starts with a header line beginning with ">".
All the lines after it (until the next ">") are the sequence.
"""

# The only letters we accept in a DNA sequence
VALID_BASES = ["A", "T", "G", "C"]


def split_header(header_line):
    """Split a header line like '>SEQ1 my gene' into ('SEQ1', 'my gene')."""
    header = header_line[1:].strip()          # remove the ">" and spaces
    if header == "":
        return "unnamed_sequence", ""
    parts = header.split(maxsplit=1)          # split at the FIRST space only
    identifier = parts[0]
    description = ""
    if len(parts) > 1:
        description = parts[1].strip()
    return identifier, description


def read_fasta(text):
    """Parse FASTA text into a list of dicts: {id, description, sequence}.

    Handles multi-line sequences, blank lines and lowercase letters.
    Raises ValueError with a friendly message if the file is empty or not FASTA.
    """
    if text.strip() == "":
        raise ValueError("The file is empty. Please upload a FASTA file with at least one sequence.")
    records = []
    current_record = None
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue                          # skip blank lines
        if line.startswith(">"):
            identifier, description = split_header(line)
            current_record = {"id": identifier, "description": description, "sequence": ""}
            records.append(current_record)
        elif current_record is None:
            raise ValueError("This does not look like a FASTA file: the first line must start with '>'.")
        else:
            # join sequence lines together, in uppercase, without spaces
            current_record["sequence"] += line.upper().replace(" ", "")
    return records


def validate_sequence(sequence):
    """Check a sequence contains only A, T, G, C.

    Returns (is_valid, list_of_bad_characters).
    An empty sequence is also treated as invalid.
    """
    bad_characters = []
    for character in sequence.upper():
        if character not in VALID_BASES and character not in bad_characters:
            bad_characters.append(character)
    is_valid = len(sequence) > 0 and len(bad_characters) == 0
    return is_valid, bad_characters


def add_validation(records):
    """Run validate_sequence on every record and store the result inside it."""
    for record in records:
        is_valid, bad_characters = validate_sequence(record["sequence"])
        record["is_valid"] = is_valid
        record["bad_characters"] = bad_characters
    return records


def get_valid_records(records):
    """Return only the records that passed validation (used for all calculations)."""
    valid_records = []
    for record in records:
        if record["is_valid"]:
            valid_records.append(record)
    return valid_records
