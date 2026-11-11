import os
import subprocess
import time

# ==============================================================================
# 1. PATH CONFIGURATION
# ==============================================================================

# Root directories
input_root = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\downloads"
output_root = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\ocr_output"

# Script paths (Updated to user's specified paths)
step1_ocr_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\makinf_all_scripts\1.py"
step2_extract_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\makinf_all_scripts\2.py"
step3_cleaner_v2_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\makinf_all_scripts\3.py"
step4_segment_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\makinf_all_scripts\4.py"
step5_speaker_cleaner_script = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\makinf_all_scripts\5.py"

# Define and create output subdirectories
raw_ocr_dir = output_root                                 # Stage 1 output (TXT)
extracted_dir = os.path.join(output_root, "01_extracted") # Stage 2 output (TXT)
final_clean_dir = os.path.join(output_root, "02_final_clean") # Stage 3 output (TXT)
raw_speeches_dir = os.path.join(output_root, "03_raw_speeches") # Stage 4 output (JSON list)
structured_dir = os.path.join(output_root, "04_structured_data") # Stage 5 output (JSON dicts)

# Ensure all directories exist
os.makedirs(raw_ocr_dir, exist_ok=True)
os.makedirs(extracted_dir, exist_ok=True)
os.makedirs(final_clean_dir, exist_ok=True)
os.makedirs(raw_speeches_dir, exist_ok=True)
os.makedirs(structured_dir, exist_ok=True)


# ==============================================================================
# 2. SESSION RANGE CONFIGURATION
# ==============================================================================

# Set the session range to process
# Set to None to process all sessions
# Example: start_session = 230, end_session = 235 will process session_230 to session_235 (inclusive)
start_session = 228# Set to a number (e.g., 230) or None for no lower limit
end_session = 228# Set to a number (e.g., 240) or None for no upper limit


# ==============================================================================
# 3. SEQUENTIAL PIPELINE EXECUTION (SINGLE FILE TEST MODE)
# ==============================================================================

# --- TEMPORARY TEST CONFIGURATION ---
# 1. Set TEST_MODE = True
# 2. REPLACE THE PATH BELOW with the exact PDF file you want to test.
TEST_MODE = False
TEST_PDF_PATH = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\downloads\session_240\2016-08-03\11.00amTo12.00Noon.pdf" 
# ------------------------------------


def is_session_in_range(dir_name):
    """Check if a directory name is within the specified session range."""
    # Extract session number from directory name (e.g., "session_230" -> 230)
    if dir_name.startswith("session_"):
        try:
            session_num = int(dir_name.split("_")[1])
            
            # Check lower bound
            if start_session is not None and session_num < start_session:
                return False
            
            # Check upper bound
            if end_session is not None and session_num > end_session:
                return False
            
            return True
        except (IndexError, ValueError):
            # If we can't parse the session number, skip it
            return False
    return False


def process_single_file(pdf_path):
    """Runs the full 5-stage pipeline for a given PDF path."""
    global total_processed
    
    # 1. Derive names and paths
    root, file = os.path.split(pdf_path)
    dir_name = os.path.basename(root)
    file_stem = os.path.splitext(file)[0]
    base_name = f"{dir_name}-{file_stem}"
    current_input_file = pdf_path # Starting input
    
    print(f"\n--- PROCESSING FILE: {base_name}.pdf (5 STAGES) ---")
    
    # --- STAGE 1: OCR (PDF -> Raw TXT) ---
    s1_output = os.path.join(raw_ocr_dir, f"{base_name}.txt")
    print(f"  [1/5] OCR: {pdf_path}")
    
    result = subprocess.run(
        ["python", step1_ocr_script, pdf_path, s1_output],
        capture_output=True,
        encoding='utf-8' # Use safe encoding
    )
    
    if result.returncode != 0:
        print(f"  [FAIL] OCR FAILED for {base_name}. Stopping pipeline for this file.")
        print(f"         Details:\n{result.stderr.strip()}")
        return
    
    current_input_file = s1_output # Input for Stage 2
    
    # --- STAGE 2: DEBATE EXTRACTION (Raw TXT -> Extracted Debate TXT) ---
    s2_output = os.path.join(extracted_dir, f"EXTRACTED_{base_name}.txt")
    print(f"  [2/5] Extraction: {os.path.basename(current_input_file)}")
    
    result = subprocess.run(
        ["python", step2_extract_script, current_input_file, s2_output], 
        capture_output=True, encoding='utf-8'
    )
    if result.returncode != 0:
        print(f"  [FAIL] Extraction FAILED for {base_name}. Stopping.")
        print(f"         Details:\n{result.stderr.strip()}")
        return
        
    current_input_file = s2_output # Input for Stage 3

    # --- STAGE 3: FINAL LINE-BY-LINE CLEANING (Extracted TXT -> Final Clean TXT) ---
    s3_output = os.path.join(final_clean_dir, f"CLEAN_{base_name}.txt")
    print(f"  [3/5] Cleaning: {os.path.basename(current_input_file)}")
    
    result = subprocess.run(
        ["python", step3_cleaner_v2_script, current_input_file, s3_output],
        capture_output=True, encoding='utf-8'
    )
    if result.returncode != 0:
        print(f"  [FAIL] Cleaning FAILED for {base_name}. Stopping.")
        print(f"         Details:\n{result.stderr.strip()}")
        return
        
    current_input_file = s3_output # Input for Stage 4

    # --- STAGE 4: RAW SPEECH SEGMENTATION (TXT -> JSON List of raw speeches) ---
    s4_output = os.path.join(raw_speeches_dir, f"RAW_SPEECHES_{base_name}.json")
    print(f"  [4/5] Segmentation: {os.path.basename(current_input_file)}")
    
    result = subprocess.run(
        ["python", step4_segment_script, current_input_file, s4_output],
        capture_output=True, encoding='utf-8'
    )
    if result.returncode != 0:
        print(f"  [FAIL] Segmentation FAILED for {base_name}. Stopping.")
        print(f"         Details:\n{result.stderr.strip()}")
        return

    current_input_file = s4_output # Input for Stage 5

    # --- STAGE 5: STRUCTURED SPEAKER/TEXT OUTPUT (JSON List -> Final Structured JSON) ---
    s5_output = os.path.join(structured_dir, f"STRUCTURED_{base_name}.json")
    print(f"  [5/5] Structuring: {os.path.basename(current_input_file)}")
    
    result = subprocess.run(
        ["python", step5_speaker_cleaner_script, current_input_file, s5_output],
        capture_output=True, encoding='utf-8'
    )

    if result.returncode != 0:
        print(f"  [FAIL] Structuring FAILED for {base_name}.")
        print(f"         Details:\n{result.stderr.strip()}")
        return

    # --- SUCCESS ---
    print(f"  [OK] END-TO-END COMPLETE for {base_name}. Data saved to {s5_output}.")
    total_processed += 1
    
# ==============================================================================
# MAIN EXECUTION BLOCK
# ==============================================================================

print("\n" + "="*80)
total_processed = 0

if TEST_MODE:
    print(f"STARTING SINGLE FILE TEST MODE on: {TEST_PDF_PATH}")
    print("================================================================================")
    
    # Check if the test file exists before starting
    if not os.path.exists(TEST_PDF_PATH):
        print(f"[ERROR] Test file not found at path: {TEST_PDF_PATH}")
    else:
        process_single_file(TEST_PDF_PATH)
        
    print("\n" + "="*80)
    print(f"SINGLE FILE TEST MODE FINISHED.")
    print("REMINDER: Set TEST_MODE = False to process all files.")
    print("================================================================================")

else:
    # --- Full Batch Mode (Original Logic) ---
    print("STARTING FULL BATCH PIPELINE (FILE BY FILE)")
    if start_session is not None or end_session is not None:
        range_str = f"session_{start_session if start_session else 'START'} to session_{end_session if end_session else 'END'}"
        print(f"SESSION RANGE FILTER: {range_str}")
    else:
        print("SESSION RANGE FILTER: ALL SESSIONS")
    print("================================================================================")
    
    for root, dirs, files in os.walk(input_root):
        dir_name = os.path.basename(root)
        if not dir_name:
            continue
        
        # Check if this directory is a session folder and within the specified range
        parent_dir = os.path.basename(os.path.dirname(root))
        session_dir = parent_dir if parent_dir.startswith("session_") else (dir_name if dir_name.startswith("session_") else None)
        
        if session_dir and not is_session_in_range(session_dir):
            continue  # Skip this session
        
        for file in files:
            if file.lower().endswith(".pdf") and ("fullday" and "full day") not in file.lower():
                pdf_path = os.path.join(root, file)
                process_single_file(pdf_path)

    print("\n" + "="*80)
    print(f"ALL PROCESSING FINISHED. Total files processed: {total_processed}")
    print(f"Final structured data is located in: {structured_dir}")
    print("================================================================================")