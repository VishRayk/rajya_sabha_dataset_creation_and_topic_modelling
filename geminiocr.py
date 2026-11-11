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
    print("Usage: python ocr.py <input_pdf_path> <output_txt_path>")
    sys.exit(1)

# Get the paths from command-line arguments
pdf_path = sys.argv[1]
output_path = sys.argv[2]
print(f"Processing PDF: {pdf_path}")
print(f"Saving to TXT: {output_path}")

try:
    # Convert PDF to images
    # print("🔄 Converting PDF to images...")
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=poppler_path)

    all_text = ""
    for i, page in enumerate(pages):
        print(f"🔍 Processing page {i+1}/{len(pages)}...")
        # OCR in Hindi + English
        text = pytesseract.image_to_string(page, lang="hin+eng")
        all_text += f"\n\n--- Page {i+1} ---\n\n{text.strip()}"

    # Save output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(all_text)

    # Note: The main script will handle the success message
    print(f"✅ OCR complete! Text saved to:\n{output_path}")

except Exception as e:
    # Print error to standard error stream so the main script can see it
    print(f"❌ Error during OCR for {pdf_path}: {e}", file=sys.stderr)
    sys.exit(1) # Exit with an error code