
import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sentence_transformers import SentenceTransformer
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from scipy.spatial.distance import pdist
from sklearn.metrics import silhouette_score
from wordcloud import WordCloud, STOPWORDS


############################################################################
# Settings

INPUT_FILE = "data/analysis/moral_profile.json"

OUTPUT_DIR = "data/analysis/hierarchical_clustering"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

N_CLUSTERS = 4

os.makedirs(OUTPUT_DIR, exist_ok=True)

WORDCLOUD_DIR = os.path.join(OUTPUT_DIR, "wordclouds")

os.makedirs(WORDCLOUD_DIR, exist_ok=True)


########################################################################
# Load moral profiles

print("Loading interview summaries...")

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

interviews = data["interviews"]

print("Total interviews:", len(interviews))


################################################
# Prepare text

documents = []
valid_interviews = []

for interview in interviews:

    summary = interview.get("moral_summary", "").strip()

    patterns = interview.get("reasoning_patterns", [])

    if not summary:
        continue

    # Combine moral summary and reasoning patterns
    combined_text = summary + " " + " ".join(patterns)

    documents.append(combined_text)

    valid_interviews.append(interview)


print("Interviews prepared:", len(documents))


#######################################################################
# Embeddings

print("\nLoading embedding model...")

model = SentenceTransformer(EMBEDDING_MODEL)

print("Generating embeddings...")

embeddings = model.encode(
    documents,
    show_progress_bar=True,
    normalize_embeddings=True
)

embeddings = np.array(embeddings)

print("Embedding shape:", embeddings.shape)


################################################################
# Hierarchical Clustering

print("\nPerforming hierarchical clustering...")

# Calculate cosine distances
distance_matrix = pdist(
    embeddings,
    metric="cosine"
)

# Perform agglomerative hierarchical clustering
linkage_matrix = linkage(
    distance_matrix,
    method="average"
)

# Assign cluster labels
cluster_labels = fcluster(
    linkage_matrix,
    t=N_CLUSTERS,
    criterion="maxclust"
)

print("Clustering complete.")
print("Number of clusters generated:", len(set(cluster_labels)))
print("\nGenerating dendrogram...")

plt.figure(figsize=(18, 9))

dendrogram(
    linkage_matrix,
    labels=[
        interview["document_id"]
        for interview in valid_interviews
    ],
    leaf_rotation=90,
    leaf_font_size=7
)

plt.title("Hierarchical Clustering of Moral Reasoning")

plt.xlabel("Interview ID")

plt.ylabel("Cosine Distance")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "dendrogram.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()

plt.close()

print("\nEvaluating clusters...")

if 1 < len(set(cluster_labels)) < len(documents):

    score = silhouette_score(
        embeddings,
        cluster_labels,
        metric="cosine"
    )

    print("Silhouette score:", round(score, 4))

results = []

for interview, cluster in zip(valid_interviews, cluster_labels):

    results.append({

        "document_id": interview["document_id"],

        "cluster": int(cluster),

        "highest_virtue_foundation":
            interview.get("highest_virtue_foundation"),

        "highest_virtue_score":
            interview.get("highest_virtue_score"),

        "moral_summary":
            interview.get("moral_summary"),

        "reasoning_patterns":
            " | ".join(
                interview.get("reasoning_patterns", [])
            )

    })


df = pd.DataFrame(results)

csv_path = os.path.join(
    OUTPUT_DIR,
    "clustered_interviews.csv"
)

df.to_csv(csv_path, index=False)

print("\nCluster assignments saved:", csv_path)


######################################################
# Wordcloud

custom_stopwords = set(STOPWORDS)

custom_stopwords.update([

    "interview",
    "interviews",
    "individual",
    "individuals",
    "people",
    "person",
    "persons",
    "would",
    "could",
    "might",
    "also",
    "one",
    "many",
    "often",
    "describes",
    "suggests",
    "demonstrates",
    "reflects",
    "shows",
    "appears",
    "reasoning",
    "moral",
    "whether",
    "interviewee",
    "across",
    "based",
    "circle",
    "text",
    "viewing"

])

print("\nGenerating word clouds...")

for cluster in sorted(df["cluster"].unique()):

    print(f"\nGenerating word cloud for Cluster {cluster}...")

    cluster_df = df[df["cluster"] == cluster]

    # Combine moral summaries
    summary_text = " ".join(
        cluster_df["moral_summary"]
        .fillna("")
        .astype(str)
    )

    # Combine reasoning patterns
    patterns_text = " ".join(
        cluster_df["reasoning_patterns"]
        .fillna("")
        .astype(str)
    )

    # Combine both sources
    combined_text = summary_text + " " + patterns_text

    if not combined_text.strip():
        print("No text available. Skipping cluster.")
        continue

    # Generate word cloud
    wordcloud = WordCloud(
        width=1800,
        height=1000,
        background_color="#FAFAF7",
        stopwords=custom_stopwords,
        colormap="twilight_shifted_r",
        max_words=120,
        collocations=False,
        min_font_size=12,
        max_font_size=180,
        relative_scaling=0.5,
        prefer_horizontal=0.9,
        margin=8,
        random_state=42
    ).generate(combined_text)

    # Display word cloud
    plt.figure(figsize=(16, 9), facecolor="#FAFAF7")

    plt.imshow(
        wordcloud,
        interpolation="bilinear"
    )

    plt.axis("off")

    plt.title(
        f"Cluster {cluster}",
        fontsize=24,
        fontweight="bold",
        pad=25
    )

    plt.tight_layout()

    # Save word cloud
    output_path = os.path.join(
        WORDCLOUD_DIR,
        f"cluster_{cluster}_wordcloud.png"
    )

    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="#FAFAF7"
    )

    plt.show()
    plt.close()

    print("Saved:", output_path)


print("\n" + "=" * 60)
print("FINAL CLUSTER RESULTS")
print("=" * 60)

print("\nNumber of interviews per cluster:")

print(
    df["cluster"]
    .value_counts()
    .sort_index()
)


print("\nVirtue foundation distribution by cluster:")

print(
    pd.crosstab(
        df["cluster"],
        df["highest_virtue_foundation"]
    )
)


print("\nAll outputs saved to:", OUTPUT_DIR)

print("\nAnalysis complete!")
