
import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sentence_transformers import SentenceTransformer
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from scipy.spatial.distance import pdist
from sklearn.metrics import silhouette_score


#######################################################################
# Settings

INPUT_FILE = "data/analysis/moral_profile.json"
OUTPUT_DIR = "data/analysis/hierarchical_clustering"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"


N_CLUSTERS = 4


#################################################################################
# Load moral profiles

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

interviews = data["interviews"]

print("Number of interviews:", len(interviews))


##########################################################################################
# Prepare interview text

documents = []
valid_interviews = []

for interview in interviews:

    summary = interview.get("moral_summary", "").strip()

    patterns = interview.get("reasoning_patterns", [])

    if not summary:
        continue

    # Combine summary and reasoning patterns
    combined_text = summary + " " + " ".join(patterns)

    documents.append(combined_text)
    valid_interviews.append(interview)

print("Interviews prepared:", len(documents))


#############################################################################
# Sentence embedding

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


#################################################################################
# Cosine distances

distance_matrix = pdist(
    embeddings,
    metric="cosine"
)

# Hierarchical clustering
linkage_matrix = linkage(
    distance_matrix,
    method="average"
)


###################################################################
# Sendrogram

os.makedirs(OUTPUT_DIR, exist_ok=True)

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
    dpi=300
)

plt.show()


#########################################################################################
# Assign cluster labels

cluster_labels = fcluster(
    linkage_matrix,
    t=N_CLUSTERS,
    criterion="maxclust"
)

print("\nCluster assignments complete.")


######################################################
# Silhouette score

if len(set(cluster_labels)) > 1 and len(set(cluster_labels)) < len(documents):

    score = silhouette_score(
        embeddings,
        cluster_labels,
        metric="cosine"
    )

    print("Silhouette score:", round(score, 4))


####################################################################
# Create results dataframe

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


###############################################################
# Save results

csv_path = os.path.join(
    OUTPUT_DIR,
    "clustered_interviews.csv"
)

df.to_csv(csv_path, index=False)


################################################################
# cluster information

print("\n" + "=" * 50)
print("CLUSTER RESULTS")
print("=" * 50)

print("\nNumber of interviews per cluster:")

print(df["cluster"].value_counts().sort_index())


print("\nVirtue foundations by cluster:")

print(
    pd.crosstab(
        df["cluster"],
        df["highest_virtue_foundation"]
    )
)


print("\nOutput saved to:", OUTPUT_DIR)
