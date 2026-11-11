import re
import sys
import os

def extract_debate(file_path, output_path):
    """
    Reads OCR text, finds the debate segment start using the logic you defined 
    (last End marker before the first Interruption), and extracts the text to the 
    end of the file, then cleans it.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"[FAIL] Error: Input file not found at {file_path}", file=sys.stderr)
        sys.exit(1)

    # Find the first interruption
    interruption_match = re.search(r"\(Interruptions\)|\(व्यवधान\)", text)
    
    if interruption_match:
        first_interrupt_pos = interruption_match.start()

        # Trace backward to find the last "(Ends)" or "समाप्त" before this
        pre_text = text[:first_interrupt_pos]
        last_end_match = list(re.finditer(r"\(Ends\)|समाप्त", pre_text))
        if last_end_match:
            start_pos = last_end_match[-1].end()
        else:
            start_pos = 0  # fallback to start if no end marker found

        # Extract debate text from the calculated start position to the end of the file
        # (This is the specific logic that avoids truncation, as verified.)
        debate_text = text[start_pos:].strip()
    else:
        # fallback: entire text if no interruptions
        debate_text = text.strip()
        
    # Optional: remove page headers (Handling the OCR script's output format)
    # Using re.DOTALL to match across newlines correctly
    debate_text = re.sub(r"\n\s*--- Page.*?---\s*\n", "\n", debate_text, flags=re.DOTALL)
    debate_text = re.sub(r"Uncorrected.*\n", "", debate_text)

    # Remove interruption markers from debate
    debate_text = re.sub(r"\(Interruptions\)|\(व्यवधान\)", "", debate_text)

    # Remove extra blank lines
    debate_text = re.sub(r"\n\s*\n", "\n\n", debate_text)

    # Save cleaned debate
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(debate_text.strip())

    print(f"[INFO] Extracted text ({len(debate_text)} chars) saved to {os.path.basename(output_path)}.")

# ====================================================================
# Command Line Execution Block
# (Required for the automated pipeline to pass file paths)
# ====================================================================
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"[FAIL] Usage: python {os.path.basename(sys.argv[0])} <input_txt_path> <output_txt_path>", file=sys.stderr)
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    extract_debate(input_file, output_file)
