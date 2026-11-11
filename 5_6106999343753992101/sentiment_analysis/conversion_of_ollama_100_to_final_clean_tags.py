import pandas as pd

# -------------------------------
# Load CSV
# -------------------------------
df = pd.read_csv(r"C:\Users\ASUS\Desktop\minip\sentiment_analysis_ollama_100.csv")

# -------------------------------
# Create llm_sentiment_score
# -------------------------------
def get_score(row):
    sentiment = str(row.get("sentiment_label", "")).lower()

    if sentiment == "positive":
        return row.get("positive_score", "")

    elif sentiment == "negative":
        return row.get("negative_score", "")

    elif sentiment == "neutral":
        return row.get("neutral_score", "")

    return ""

# -------------------------------
# Create llm_sentiment_tags
# -------------------------------
def get_tags(row):
    sentiment = str(row.get("sentiment_label", "")).lower()

    if sentiment == "positive":
        return row.get("top_positive_words", "")

    elif sentiment == "negative":
        return row.get("top_negative_words", "")

    elif sentiment == "neutral":
        return row.get("top_neutral_words", "")

    return ""

# Apply functions
df["llm_sentiment_score"] = df.apply(get_score, axis=1)
df["llm_sentiment_tags"] = df.apply(get_tags, axis=1)

# -------------------------------
# Remove old score + word columns
# -------------------------------
columns_to_drop = [
    "positive_score",
    "negative_score",
    "neutral_score",
    "compound_score",
    "top_positive_words",
    "top_negative_words",
    "top_neutral_words"
]

df = df.drop(columns=columns_to_drop, errors="ignore")

# -------------------------------
# Save final cleaned CSV
# -------------------------------
output_path = r"C:\Users\ASUS\Desktop\minip\sentiment_final_cleaned_tags.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print("✅ Final CSV created successfully!")
print("📁 Saved as:", output_path)
