import os
import json
import re
import pandas as pd

def extract_date_time(filename):
    """
    Extract date + time from wide variety of parliamentary filename patterns.
    """

    # --- 0. Extract DATE (always required) ---
    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
    if not date_match:
        return None, None
    date = date_match.group(1)

    # --- Skip FullDay files entirely ---
    if "fullday" in filename.lower():
        return date, "SKIP_FULLDAY"

    # -----------------------------
    # 1. 12.00NoonTo13.00pm
    # -----------------------------
    pat1 = re.search(r'(\d{1,2}\.\d{2})(?:AM|PM|am|pm|Noon|noon)?\s*To\s*(\d{1,2}\.\d{2})', filename)
    if pat1:
        return date, pat1.group(1).replace(".", ":")

    # -----------------------------
    # 2. 11.00am or 2.00Noon
    # -----------------------------
    pat2 = re.search(r'(\d{1,2}\.\d{2})\s*(?:AM|PM|am|pm|Noon|noon)', filename)
    if pat2:
        return date, pat2.group(1).replace(".", ":")

    # -----------------------------
    # 3. -2.00.json
    # -----------------------------
    pat3 = re.search(r'-(\d{1,2})\.(\d{2})', filename)
    if pat3:
        return date, f"{pat3.group(1)}:{pat3.group(2)}"

    # -----------------------------
    # 4. -2-3.json or -12-1(1).json
    # -----------------------------
    pat4 = re.search(r'-(\d{1,2})-(\d{1,2})', filename)
    if pat4:
        return date, f"{pat4.group(1)}:00"

    # -----------------------------
    # 5. -29.07.2021.json → date format, no time
    # -----------------------------
    pat5 = re.search(r'-(\d{1,2})\.(\d{2})\.(\d{4})', filename)
    if pat5:
        return date, "NA"

    # -----------------------------
    # 6. Question Hour
    # -----------------------------
    if "question" in filename.lower():
        return date, "QuestionHour"

    # fallback
    return date, "NA"



def collect_jsons(root_dir):

    unwanted_speakers = {
        "mr. chairman", "chairman", "unknown",
        "mr. deputy chairman", "shri up-sabhapati",
        "श्री उपसभापति", "अध्यक्ष", "सभापति"
    }

    all_records = []

    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:

            if not fname.endswith(".json"):
                continue

            # Extract date/time
            date, time = extract_date_time(fname)

            # No date or explicitly skip FullDay
            if not date or time == "SKIP_FULLDAY":
                continue

            if not time:
                print(f"⚠ Skipped (No time): {fname}")
                continue

            fpath = os.path.join(dirpath, fname)

            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)

                for entry in data:
                    speaker = str(entry.get("speaker", "")).strip()
                    speech = str(entry.get("speech", "")).strip()

                    if not speech:
                        continue
                    if any(bad in speaker.lower() for bad in unwanted_speakers):
                        continue

                    all_records.append({
                        "date": date,
                        "time": time,
                        "speaker": speaker,
                        "speech": speech
                    })

            except Exception as e:
                print(f"❌ Error in {fname}: {e}")

    return pd.DataFrame(all_records)



if __name__ == "__main__":
    input_dir = r"C:\Users\Vishal\Desktop\vshal\MINI_PROJECT\ocr_output\04_structured_data"

    df = collect_jsons(input_dir)
    print("\n✅ Total valid speeches collected:", len(df))

    df.to_csv("compiled_speeches_9.csv", index=False, encoding="utf-8-sig")
    print("📁 Saved compiled_speeches_FINAL.csv")
