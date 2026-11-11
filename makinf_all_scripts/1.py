import sys
from pdf2image import convert_from_path
import pytesseract
import os

# --- Configuration (Keep these hardcoded) ---
poppler_path = r"C:\poppler-25.07.0\Library\bin"
tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = tesseract_path

# --- Argument Handling ---
if len(sys.argv) != 3:
    # Note: Using 'ocr.py' in usage for consistency with user's original message
    print("Usage: python ocr.py <input_pdf_path> <output_txt_path>", file=sys.stderr)
    sys.exit(1)

# Get the paths from command-line arguments
pdf_path = sys.argv[1]
output_path = sys.argv[2]
# Suppressing internal print statements to reduce subprocess noise and encoding errors.

try:
    # Convert PDF to images
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=poppler_path)

    all_text = ""
    for i, page in enumerate(pages):
        # Optional detailed progress: uncomment if needed for deep debugging
        print(f"[STATUS] Processing page {i+1}/{len(pages)}...", file=sys.stderr)
        
        # OCR in Hindi + English
        text = pytesseract.image_to_string(page, lang="hin+eng")
        all_text += f"\n\n--- Page {i+1} ---\n\n{text.strip()}"

    # Save output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(all_text)

    # Success output is now handled by the main orchestrator script (run_pipeline.py)

except Exception as e:
    # FIX: Replaced the '❌' emoji with [ERROR] for safe ASCII output on Windows systems.
    print(f"[ERROR] Error during OCR for {pdf_path}: {e}", file=sys.stderr)
    sys.exit(1) # Exit with an error code
