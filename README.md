# 🏛️ Rajya Sabha Dataset Creation & Topic Modelling

A comprehensive NLP pipeline for extracting, cleaning, structuring, and analysing speech data from Indian Parliamentary (Rajya Sabha) debate PDFs. The project applies topic modelling and deep learning to uncover the thematic structure of parliamentary discourse across multiple sessions.

---

## 📌 Project Overview

Indian Parliamentary proceedings are published as scanned PDFs in bilingual format (Hindi + English). This project builds a full end-to-end pipeline that:

1. **Extracts** raw text from scanned debate PDFs using OCR
2. **Cleans** and normalises the transcripts (removing noise, page numbers, OCR artefacts)
3. **Segments** speeches by speaker using bilingual regex patterns (Hindi titles like श्री, श्रीमती + English titles like SHRI, MR.)
4. **Models topics** using LDA, BERTopic, and custom clustering approaches
5. **Maps speeches to topics** using multilingual sentence embeddings
6. **Classifies** speeches using fine-tuned deep learning models

---

## 🗂️ Repository Structure

```
📦 rajya_sabha_dataset_creation_and_topic_modelling
│
├── 📁 15thoc/                        ← End-to-end Data Pipeline
│   ├── 1_reading.py                  ← Step 1: OCR (PDF → raw text via Tesseract + Poppler)
│   ├── 2_cropping.py                 ← Step 2: Extract debate section from full-day transcripts
│   ├── 3_cleaner.py                  ← Step 3: Text cleaning (slashes, noise, duplicates)
│   ├── 4_speaker_wise.py             ← Step 4: Segment text by speaker into JSON
│   ├── 5_object_making.py            ← Step 5: Structure speeches into rich JSON objects
│   └── combined.py                   ← 🔁 Master runner: runs all 5 steps across sessions
│
├── lda.py                            ← LDA topic interpretation & coherence scoring
├── mapping.py                        ← Map speeches → topics using multilingual embeddings
├── topicmodelling.ipynb              ← Topic modelling: LDA, BERTopic, coherence evaluation
├── olalalalalala.ipynb               ← Ollama-based topic rephrasing & label refinement
├── clustering_on_topics.ipynb        ← K-Means / hierarchical clustering on topic embeddings
├── cluster_eda.ipynb                 ← EDA and visualisation of speech clusters
├── dl_models.ipynb                   ← Deep learning models for speech classification
└── README.md
```

---

## 🔧 Pipeline — `15thoc/`

The `15thoc/` folder contains a modular, 5-stage data pipeline. Each stage is independently runnable but they are orchestrated together by `combined.py`.

### Stage-by-Stage Breakdown

| Stage | Script | Input | Output |
|-------|--------|-------|--------|
| 1 | `1_reading.py` | PDF file | Raw OCR text (`.txt`) |
| 2 | `2_cropping.py` | Raw OCR text | Debate-section text (`.txt`) |
| 3 | `3_cleaner.py` | Debate text | Cleaned text (`.txt`) |
| 4 | `4_speaker_wise.py` | Cleaned text | Speaker-segmented speeches (`.json`) |
| 5 | `5_object_making.py` | Speeches JSON | Rich speech objects (`.json`) |

#### Running the Full Pipeline

```bash
python 15thoc/combined.py
# Enter start session number (e.g., 210)
# Enter end session number  (e.g., 230)
```

This walks through all PDFs in the `downloads/` directory for the specified session range and runs all 5 stages.

#### Running Individual Stages

```bash
python 15thoc/1_reading.py    <input.pdf>     <output.txt>
python 15thoc/2_cropping.py   <input.txt>     <output.txt>
python 15thoc/3_cleaner.py    <input.txt>     <output.txt>
python 15thoc/4_speaker_wise.py <input.txt>   <output.json>
python 15thoc/5_object_making.py <input.json> <output.json>
```

---

## 🧠 Topic Modelling

### `topicmodelling.ipynb`
- Trains **LDA** models on cleaned speech text
- Evaluates topics using **coherence scores** (C_V, C_NPMI)
- Experiments with different numbers of topics
- Produces per-topic top-words and coherence heatmaps

### `lda.py`
- Reads LDA output CSV and interprets each cluster
- Computes a **Focus Score** measuring topic coherence
- Auto-labels topics from top keywords
- Saves interpreted topics to `interpreted_topics.csv`

### `olalalalalala.ipynb`
- Uses a locally running **Ollama** LLM to rephrase and refine topic labels
- Converts raw LDA keyword clusters into human-readable topic descriptions
- Handles bilingual (Hindi + English) topic contexts

---

## 🗺️ Speech-to-Topic Mapping — `mapping.py`

Uses **multilingual sentence embeddings** to match each speech to its closest topic:

- Model: `paraphrase-multilingual-MiniLM-L12-v2` (handles Hindi + English)
- Computes cosine similarity between speech embeddings and topic embeddings
- Assigns each speech a `Predicted_Topic` and `Similarity_Score`
- Output saved to `speech_topic_mapping_output.csv`

```bash
python mapping.py
```

---

## 🔵 Clustering — `clustering_on_topics.ipynb` & `cluster_eda.ipynb`

After topics are modelled and speeches are mapped, clustering is applied to group speeches into coherent thematic clusters.

### `clustering_on_topics.ipynb`
- Applies **K-Means** and hierarchical clustering on speech/topic embeddings
- Experiments with different values of K to find optimal cluster count
- Generates cluster labels and assigns each speech to a cluster

### `cluster_eda.ipynb`
- **Exploratory Data Analysis** of the resulting clusters
- Visualises cluster distributions using UMAP 2D projections
- Analyses which topics / speakers dominate each cluster
- Produces cluster summary statistics and visualisations

---

## 🤖 Deep Learning Models — `dl_models.ipynb`

Experiments with neural approaches for speech classification:
- Fine-tuning transformer models on labelled parliamentary speech data
- Multi-class topic classification
- Evaluation metrics (accuracy, F1, confusion matrix)

---

## 🛠️ Requirements

### System Dependencies
- **Tesseract OCR** – for text extraction from scanned PDFs
- **Poppler** – required by `pdf2image` to convert PDF pages to images

### Python Dependencies

```bash
pip install pdf2image pytesseract pillow
pip install pandas numpy scikit-learn
pip install sentence-transformers
pip install gensim                     # for LDA
pip install bertopic                   # for BERTopic
pip install transformers torch         # for DL models
```

> **Note:** Tesseract should be configured with `hin+eng` language pack for bilingual Hindi-English OCR.

---

## 📊 Dataset

The dataset is built from Rajya Sabha debate PDFs sourced from the official [Rajya Sabha website](https://rajyasabha.nic.in/). Debates span across multiple parliamentary sessions and cover a wide range of policy topics including agriculture, defence, economy, education, environment, and more.

> ⚠️ Raw CSVs and large data files are **not included** in this repository due to their large size.

---

## 👥 Authors

Developed as a Mini Project exploring NLP on Indian Parliamentary discourse.
