import pandas as pd
import subprocess
from tqdm import tqdm
import json
import time
import re

# -----------------------------------------
# Load & filter dataset
# -----------------------------------------
df = pd.read_csv(r"C:\Users\ASUS\Desktop\minip\compiled_speeches.csv")
print("Original shape:", df.shape)

# Filter speeches with > 10 words
df_filtered = df[df["speech"].apply(lambda x: len(str(x).split()) > 10)]

# *** USE ONLY FIRST 100 ROWS ***
df_sample = df_filtered.head(30).copy()

print("Using only:", df_sample.shape)

# -----------------------------------------
# BASE PROMPT for Sentiment
# -----------------------------------------
BASE_PROMPT = """
You are an expert sentiment analysis model for Indian political speeches.

Your job:
Analyze the given speech and return its sentiment scores using the following strict JSON format.

MANDATORY FORMAT (JSON ONLY):
{
  "sentiment_label": "Positive / Negative / Neutral",
  "positive_score": <float between 0 and 1>,
  "negative_score": <float between 0 and 1>,
  "neutral_score": <float between 0 and 1>,
  "compound_score": <float between -1 and 1>,
  "top_positive_words": ["word1", "word2", ...],
  "top_negative_words": ["word1", "word2", ...],
  "top_neutral_words": ["word1", "word2", ...]
}

Rules:
- RETURN ONLY VALID JSON.
- sentiment_label must be based on compound_score.
- Extract top words found in the speech contributing to each sentiment.
- No explanations, no notes, no formatting outside JSON.
- JSON must be clean and parseable.
"""

# -----------------------------------------
# Stable Ollama Call Function
# -----------------------------------------
def analyze_sentiment(prompt_text):
    for attempt in range(3):
        try:
            result = subprocess.run(
                ["ollama", "run", "llama3.2:latest"],
                input=prompt_text,
                text=True,
                capture_output=True,
                timeout=180,
                encoding="utf-8",    # FIX for Windows decoding
                errors="ignore"      # ignore invalid bytes
            )

            output = result.stdout.strip()

            if not output or "error" in output.lower():
                time.sleep(1)
                continue

            json_data = extract_json(output)
            if json_data:
                return json_data

        except Exception as e:
            last_error = str(e)
            time.sleep(1)

    return None

# -----------------------------------------
# Extract JSON from LLM output
# -----------------------------------------
def extract_json(text):
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        return None
    return None

# -----------------------------------------
# Run Sentiment on 100 rows
# -----------------------------------------
sentiment_label = []
pos_scores = []
neg_scores = []
neu_scores = []
compound_scores = []
pos_words = []
neg_words = []
neu_words = []

for speech in tqdm(df_sample["speech"], desc="Processing Sentiments (100 rows)"):
    prompt = BASE_PROMPT + f"\nSpeech Input:\n{speech}\n\nOutput (JSON only):\n"
    response = analyze_sentiment(prompt)

    if response is None:
        sentiment_label.append("ERROR")
        pos_scores.append(0)
        neg_scores.append(0)
        neu_scores.append(0)
        compound_scores.append(0)
        pos_words.append("")
        neg_words.append("")
        neu_words.append("")
        continue

    sentiment_label.append(response.get("sentiment_label", "ERROR"))
    pos_scores.append(response.get("positive_score", 0))
    neg_scores.append(response.get("negative_score", 0))
    neu_scores.append(response.get("neutral_score", 0))
    compound_scores.append(response.get("compound_score", 0))
    pos_words.append(", ".join(response.get("top_positive_words", [])))
    neg_words.append(", ".join(response.get("top_negative_words", [])))
    neu_words.append(", ".join(response.get("top_neutral_words", [])))

# -----------------------------------------
# Save CSV
# -----------------------------------------
df_sample["sentiment_label"] = sentiment_label
df_sample["positive_score"] = pos_scores
df_sample["negative_score"] = neg_scores
df_sample["neutral_score"] = neu_scores
df_sample["compound_score"] = compound_scores
df_sample["top_positive_words"] = pos_words
df_sample["top_negative_words"] = neg_words
df_sample["top_neutral_words"] = neu_words

df_sample.to_csv(
    "sentiment_analysis_ollama_100.csv",
    index=False,
    encoding="utf-8"
)

print("✅ Sentiment analysis completed for first 100 speeches.")
print("📁 File saved as sentiment_analysis_ollama_100.csv")
