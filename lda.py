# -----------------------------
# Interpret LDA Topics from CSV
# -----------------------------
import pandas as pd
import re
from collections import Counter

# ---- STEP 1: Read CSV ----
lda_df = pd.read_csv("lda_topics.csv")
print(f"✅ Loaded {len(lda_df)} topic entries from LDA output.")

# ---- STEP 2: Extract clean words from TopWords ----
def extract_words(topic_str):
    """Extract all quoted words from a string like 0.014*"trade" + ..."""
    return re.findall(r'"(.*?)"', topic_str)

lda_df["Words"] = lda_df["TopWords"].apply(extract_words)

# ---- STEP 3: Aggregate all words per cluster ----
cluster_keywords = (
    lda_df.groupby("Cluster")["Words"]
    .apply(lambda lists: [w for sublist in lists for w in sublist])
    .reset_index()
)

# ---- STEP 4: Get top N words per cluster ----
TOP_N = 5
cluster_keywords["Top_Keywords"] = cluster_keywords["Words"].apply(
    lambda words: [w for w, _ in Counter(words).most_common(TOP_N)]
)

# ---- STEP 5: Generate automatic topic labels ----
def label_from_keywords(words):
    """Generate short readable topic label."""
    if not words:
        return "Unclear"
    joined = ", ".join(words[:3])
    # Heuristic: Combine first two with "&" if they make sense
    if len(words) >= 2:
        return f"{words[0].capitalize()} & {words[1].capitalize()}"
    else:
        return words[0].capitalize()

cluster_keywords["Auto_Label"] = cluster_keywords["Top_Keywords"].apply(label_from_keywords)

# ---- STEP 6: Compute "Focus Score" based on keyword dominance ----
# (more repeated top words => more coherent topic)
def focus_score(words):
    if not words: return 0
    word_counts = Counter(words)
    max_freq = word_counts.most_common(1)[0][1]
    score = round(5 + 5 * (max_freq / len(words)), 2)
    return min(score, 10)

cluster_keywords["Focus_Score"] = cluster_keywords["Words"].apply(focus_score)

# ---- STEP 7: Prepare clean summary ----
summary = cluster_keywords[["Cluster", "Top_Keywords", "Auto_Label", "Focus_Score"]]
summary["Top_Keywords"] = summary["Top_Keywords"].apply(lambda x: ", ".join(x))

print("\n🧠 Cluster-Level Topic Summary:\n")
print(summary.to_string(index=False))

# ---- STEP 8: Save results ----
summary.to_csv("interpreted_topics.csv", index=False)
print("\n📁 Saved interpreted topics as 'interpreted_topics.csv'")
