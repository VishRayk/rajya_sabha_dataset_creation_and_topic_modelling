# segment_by_speaker.py
# Segments the cleaned debate text into individual speeches based on speaker prefixes.

import re
import json
import sys
import os

def segment_and_save(input_file_path: str, output_file_path: str):
    """
    Reads cleaned text, splits it by speaker markers, and saves the list of speeches to a JSON file.
    """
    try:
        # Read the text file
        with open(input_file_path, "r", encoding="utf-8") as f:
            raw_text = f.read()
    except FileNotFoundError:
        print(f" Error: Input file not found at {input_file_path}", file=sys.stderr)
        sys.exit(1)

    # print(f"✅ File loaded successfully from {os.path.basename(input_file_path)}.")
    # print(f"Total characters: {len(raw_text)}")

    # -----------------------------------------------
    # Detect and split by speaker names
    # -----------------------------------------------

    # Regex pattern to find the start of a new speech.
    # It splits ONLY when the prefix is at the start of a NEW LINE (\n)
    # The parentheses () create a capturing group, which keeps the delimiter (the speaker name) in the resulting list.
    SPEAKER_SPLIT_PATTERN = r"\n(?=(?:श्री|सुश्री|श्रीमती|MR\.|SHRI|MS\.))"
    
    # Use regex to split speeches by these markers (while keeping the speaker name)
    segments = re.split(SPEAKER_SPLIT_PATTERN, raw_text)

    # Remove extra whitespace and filter out tiny fragments (e.g., empty strings or markers that were split)
    # The first segment is often a header or empty, so we check its length.
    speeches = [seg.strip() for seg in segments if len(seg.strip().split()) > 5]

    print(f"Extracted {len(speeches)} speeches.")

    # -----------------------------------------------
    # Save output
    # -----------------------------------------------
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_file_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    with open(output_file_path,"w",encoding="utf-8") as f:
        json.dump(speeches, f, ensure_ascii=False, indent=4)
    
    print(f"Speeches saved successfully to: {output_file_path}")
    
# ====================================================================
# Command Line Execution Block
# ====================================================================
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {os.path.basename(sys.argv[0])} <input_txt_path> <output_json_path>", file=sys.stderr)
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    segment_and_save(input_file, output_file)