# speaker_cleaner.py
# FIXED: Accurate Speaker Extraction with Colon Handling and advanced cleaning.

import re
import unicodedata
import json
import sys
import os

# Devanagari Unicode range
DEV = r"\u0900-\u097F"


def fix_hindi_spacing_v2(text):
    """
    Correct spacing issues in Hindi text while keeping normal spaces intact.
    """
    # Remove multiple dots / ellipses
    text = re.sub(r"\.{2,}", ".", text)

    # Split into tokens by space
    tokens = text.split()
    fixed_tokens = []
    buffer = []

    for tok in tokens:
        # If token is single Hindi letter, it's likely OCR split
        if re.fullmatch(rf"[{DEV}]", tok):
            buffer.append(tok)
        else:
            if buffer:
                # Join buffered Hindi letters
                fixed_tokens.append("".join(buffer))
                buffer = []
            fixed_tokens.append(tok)
            
    if buffer:
        fixed_tokens.append("".join(buffer))

    text = " ".join(fixed_tokens)

    # Fix Hindi + English boundaries (ensure a space between languages)
    text = re.sub(rf"([{DEV}])([A-Za-z0-9])", r"\1 \2", text)
    text = re.sub(rf"([A-Za-z0-9])([{DEV}])", r"\1 \2", text)

    # Fix spaces before punctuation
    text = re.sub(r"\s+([.,।?!])", r"\1", text)
    # Ensure space after punctuation if missing
    text = re.sub(r"([।?!,\.])([^\s])", r"\1 \2", text)

    # Normalize multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def extract_speaker_clean_v2(text):
    """
    Extract speaker and clean speech text with proper colon handling.
    """
    # Normalize Unicode and remove leading dots/spaces
    text = unicodedata.normalize("NFKC", text).strip()
    text = re.sub(r"^\.+", "", text)

    speaker = "Unknown"
    speech_text = text

    # STRATEGY 1: Check for colon separator first (most reliable)
    if ":" in text:
        parts = text.split(":", 1)
        potential_speaker = parts[0].strip()
        
        # Validate if it looks like a speaker name
        if len(potential_speaker) < 100 and (
            re.search(r"[A-Z]{2,}", potential_speaker) or 
            re.search(rf"[{DEV}]", potential_speaker) 
        ):
            speaker = potential_speaker
            speech_text = parts[1].strip()
    
    # STRATEGY 2: If no colon, try pattern matching
    else:
        # Enhanced speaker regex covering titles and all-caps names
        speaker_patterns = [
            rf"^(श्री|सुश्री|श्रीमती|डॉ\.?|कुमारी)\s+([{DEV}\s]+?)(?=\s*:|\s*$)",
            r"^(MR\.|MS\.|MRS\.|DR\.|PROF\.|SHRI|SHRIMATI|SMT\.|KUMARI)\s+([A-Z][A-Za-z\s\.]+?)(?=\s*:|\s*$)",
            r"^([A-Z][A-Z\s\.]+?)(?=\s*:|\s*$)",
        ]
        
        for pattern in speaker_patterns:
            match = re.match(pattern, text, flags=re.IGNORECASE)
            if match:
                speaker = match.group(0).strip()
                speech_text = text[len(speaker):].strip()
                # Remove leading colon if present (was missed by Strategy 1)
                speech_text = re.sub(r"^:\s*", "", speech_text)
                break

    # --- Clean the speech text ---
    
    # Remove ellipses or long dot chains (already done in fix_hindi_spacing, but as safety)
    speech_text = re.sub(r"\.{2,}", " ", speech_text)

    # Remove procedural noise (using \b for word boundaries)
    procedural_patterns = [
        r"\bhonou?rable\s+speaker\b", r"\bmadam\s+speaker\b", r"\bmr\.?\s+deputy\s+chairman\b",
        r"\bmr\.?\s+chairman\b", r"\(applause\)", r"\(laughter\)", r"\bthank\s+you\b", r"\(order\)",
        r"\bhear\s+hear\b", r"\(expunged\)", r"\(interruptions\)", r"\(व्यवधान\)"
    ]
    for p in procedural_patterns:
        speech_text = re.sub(p, " ", speech_text, flags=re.IGNORECASE)

    # Keep only Hindi/English letters, numbers, and core punctuation (remove special chars)
    speech_text = re.sub(rf"[^A-Za-z0-9{DEV}\s.,?!।]", " ", speech_text)
    
    # Apply advanced Hindi spacing fixes
    speech_text = fix_hindi_spacing_v2(speech_text)
    
    # Final space normalization
    speech_text = re.sub(r"\s+", " ", speech_text).strip()

    return {"speaker": speaker, "speech": speech_text}


def process_speeches_file(input_path, output_path):
    """Loads JSON speeches, processes each one, and saves the final JSON structure."""
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            speeches = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: Input JSON file not found at {input_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Error: Could not decode JSON file at {input_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded {len(speeches)} raw speech segments from {os.path.basename(input_path)}.")

    speech_objects = []
    for s in speeches:
        if len(s.strip()) > 10: # Minimum length filter
            obj = extract_speaker_clean_v2(s)
            # Only add if we got meaningful speech content after cleaning
            if obj["speech"]:
                speech_objects.append(obj)

    print(f"Extracted and cleaned {len(speech_objects)} final speech objects.")
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Save to file
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(speech_objects, f, ensure_ascii=False, indent=4)

    print(f"Final structured data saved to: {output_path}")

# ====================================================================
# Command Line Execution Block
# ====================================================================
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {os.path.basename(sys.argv[0])} <input_json_path> <output_json_path>", file=sys.stderr)
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    process_speeches_file(input_file, output_file)