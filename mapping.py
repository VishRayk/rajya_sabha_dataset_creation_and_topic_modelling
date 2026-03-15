import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer

# -----------------------------------------
# Load your CSVs
# -----------------------------------------

df_speeches = pd.read_csv('compiled_speeches.csv')
df_topics = pd.read_csv('interpreted_topics.csv')

# -----------------------------------------
# Prepare topic descriptions
# Combine Auto_Label + Top_Keywords for better embeddings
# -----------------------------------------

df_topics["topic_text"] = df_topics["Auto_Label"].astype(str) + " : " + df_topics["Top_Keywords"].astype(str)

# -----------------------------------------
# Load LOCAL embedding model (no API)
# For Hindi + English mixed speeches
# -----------------------------------------

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# -----------------------------------------
# Embed topics
# -----------------------------------------

topic_embeddings = model.encode(df_topics["topic_text"].tolist(), show_progress_bar=True)
df_topics["embedding"] = list(topic_embeddings)

# -----------------------------------------
# Cosine similarity function
# -----------------------------------------

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# -----------------------------------------
# Embed speeches
# -----------------------------------------

speech_embeddings = model.encode(df_speeches["speech"].fillna("").tolist(), show_progress_bar=True)
df_speeches["embedding"] = list(speech_embeddings)

# -----------------------------------------
# Match each speech → highest similarity topic
# -----------------------------------------

best_topics = []
similarities = []

for speech_vec in speech_embeddings:
    scores = [cosine_similarity(speech_vec, tvec) for tvec in topic_embeddings]
    idx = np.argmax(scores)
    
    best_topics.append(df_topics.iloc[idx]["Auto_Label"])
    similarities.append(scores[idx])

df_speeches["Predicted_Topic"] = best_topics
df_speeches["Similarity_Score"] = similarities

# -----------------------------------------
# Save output (optional)
# -----------------------------------------

df_speeches[["date", "speaker","speech", "Predicted_Topic", "Similarity_Score"]].to_csv('speech_topic_mapping_output_14_Nov.csv', index=False)

print(df_speeches[["date", "speaker", "Predicted_Topic", "Similarity_Score"]].head())
