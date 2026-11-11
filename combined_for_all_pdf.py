import os
import subprocess

# --- Paths ---
input_root = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\downloads"
output_root = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\ocr_output"
ocr_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\geminiocr.py"

# --- Create output folder if not exists ---
os.makedirs(output_root, exist_ok=True)

# --- Walk through all subfolders ---
for root, dirs, files in os.walk(input_root):
    dir_name = os.path.basename(root)
    if not dir_name:
        continue  # skip root folder if empty

    for file in files:
        # Process only PDFs that do NOT contain "FullDay"
        if file.lower().endswith(".pdf") and "fullday" not in file.lower():
            pdf_path = os.path.join(root, file)
            
            # Build output filename: dirname-inputfilename.txt
            file_stem = os.path.splitext(file)[0]
            output_file_name = f"{dir_name}-{file_stem}.txt"
            output_file = os.path.join(output_root, output_file_name)

            print(f"🚀 Starting OCR for: {pdf_path}")
            subprocess.run(["python", ocr_script, pdf_path, output_file])            
            print(f"✅ Saved: {output_file}\n")

print("🎉 All eligible PDFs processed successfully!")
