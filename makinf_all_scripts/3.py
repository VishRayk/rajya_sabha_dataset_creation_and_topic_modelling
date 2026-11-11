# cleaner_v2.py
# Safe cleaning for parliamentary transcript-like text.

import re
import sys
from pathlib import Path
import os

# --- Compiled Regexes ---
RE_PAREN_WITH_SLASH = re.compile(r'\([^)]*\/[^)]*\)', flags=re.UNICODE) 
RE_HYPHEN_SLASH_FRAGMENT = re.compile(
    r'-\s*(?:[A-Za-z0-9]+(?:\s*[-/]\s*[A-Za-z0-9\.]+)+(?:\s*[-/]\s*[A-Za-z0-9\.]+)*)',
    flags=re.UNICODE) 
RE_ANY_CONTAIN_SLASH = re.compile(r'[A-Za-z0-9\-\./\s]{0,120}\/[A-Za-z0-9\-\./\s]{0,120}', flags=re.UNICODE)

RE_DOTTED_NOISE = re.compile(r'\.{2,}\s*\(?\s*(Interruptions|व्यवधान)\s*\)?\s*\.{0,}', flags=re.IGNORECASE | re.UNICODE)
RE_SMALL_PARENS_NOISE = re.compile(
    r'\(\s*(?:AIA|AIM|HK/C|HK-SC|HK/SC|KSK/D|Contd\.?|Contd|Contd by|Ends\.)\s*\)',
    flags=re.IGNORECASE | re.UNICODE)

RE_MANY_DOTS = re.compile(r'\.{3,}', flags=re.UNICODE)
RE_PAGE_NUMBER = re.compile(r'^\s*\*?\d+\s*$')
RE_DUP_WORDS = re.compile(r'\b(\w+)(?:\s+\1\b)+', flags=re.IGNORECASE)
RE_LONG_GARBAGE = re.compile(r'[^\w\s]{6,}', flags=re.UNICODE)

# --- Cleaning Function ---

def clean_line_preserve_breaks(line: str) -> str:
    """
    Clean a single line and return the cleaned text (without newline).
    """
    s = line 
    # 1) quick removal of parenthetical sequences that contain slashes
    s = RE_PAREN_WITH_SLASH.sub('', s)

    # 2) fragments that start with hyphen and include slashes/dashes
    s = RE_HYPHEN_SLASH_FRAGMENT.sub('', s)

    # 3) robust: remove any contiguous substring that contains a '/' 
    s = RE_ANY_CONTAIN_SLASH.sub('', s)

    # 4) remove the noisy dotted parenthetical patterns
    s = RE_DOTTED_NOISE.sub('', s)

    # 5) remove short parenthetical acronyms/noise
    s = RE_SMALL_PARENS_NOISE.sub('', s)

    # 6) collapse extremely long runs of dots into an ellipsis
    s = RE_MANY_DOTS.sub('...', s)

    # 7) collapse duplicate adjacent words
    s = RE_DUP_WORDS.sub(r'\1', s)

    # 8) remove long punctuation-only garbage (conservative)
    def _long_garbage_repl(m):
        token = m.group(0)
        # measure proportion of letters (incl. Devanagari) vs punctuation
        # This targets lines mostly made of technical characters/punctuation
        letters = re.findall(r'[A-Za-z\u0900-\u097F\u00C0-\u024F0-9]', token)
        if len(letters) / max(1, len(token)) < 0.25:
            return ''
        return token
    s = RE_LONG_GARBAGE.sub(_long_garbage_repl, s)

    # 9) tidy whitespace
    s = re.sub(r'[ \t]{2,}', ' ', s).strip()

    return s


def clean_file(input_path: Path, output_path: Path):
    """Reads a file line by line, cleans it while preserving line count, and writes output."""
    try:
        with input_path.open('r', encoding='utf-8') as inf:
            lines = inf.readlines()
    except FileNotFoundError:
        print(f" Error: Input file not found at {input_path}", file=sys.stderr)
        return

    out_lines = []
    for raw in lines:
        has_nl = raw.endswith('\n')
        line_body = raw[:-1] if has_nl else raw

        # Preserve line count: if page-number-only line, output a blank line
        if RE_PAGE_NUMBER.match(line_body):
            out_lines.append('\n')
            continue

        cleaned = clean_line_preserve_breaks(line_body)

        # If line content was entirely cleaned out, write a blank line
        if cleaned == '':
            out_lines.append('\n')
        else:
            # Re-add newline if it was present in the original line
            out_lines.append(cleaned + ('\n' if has_nl else ''))

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write output
    with output_path.open('w', encoding='utf-8') as outf:
        outf.writelines(out_lines)

    print(f" Final cleaning complete for {input_path.name}. Saved to: {output_path}")


# ====================================================================
# Command Line Execution Block (Handles Arguments)
# ====================================================================
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {os.path.basename(sys.argv[0])} <input_txt_path> <output_txt_path>", file=sys.stderr)
        sys.exit(1)
        
    INPUT_PATH = Path(sys.argv[1])
    OUTPUT_PATH = Path(sys.argv[2])
    
    clean_file(INPUT_PATH, OUTPUT_PATH)