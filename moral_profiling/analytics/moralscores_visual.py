
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

#####################################################################
# Load Data

INPUT_FILE = Path("data/analysis/emfd_interview_scores.json")
OUTPUT_DIR = Path("data/analysis")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

df = pd.DataFrame(data)

virtue_columns = [
    "care.virtue",
    "fairness.virtue",
    "loyalty.virtue",
    "authority.virtue",
    "sanctity.virtue"
]

virtue_names = [
    "Care",
    "Fairness",
    "Loyalty",
    "Authority",
    "Sanctity"
]

# Remove interviews with missing virtue scores
df = df.dropna(subset=virtue_columns).copy()

ranked_scores = df[virtue_columns].rank(
    axis=1,
    ascending=False,
    method="first"
)

ranked_scores.columns = virtue_names

################################################################
# Organize  rankings

ranked_data = []

for index, row in ranked_scores.iterrows():

    for virtue in virtue_names:

        rank = int(row[virtue])

        ranked_data.append({
            "document_id": df.loc[index, "document_id"],
            "virtue": virtue,
            "rank": rank
        })

ranked_df = pd.DataFrame(ranked_data)

heatmap_data = ranked_df.pivot_table(
    index="rank",
    columns="virtue",
    values="document_id",
    aggfunc="nunique",
    fill_value=0
)

# Ensure correct ordering
heatmap_data = heatmap_data.reindex(
    index=[1, 2, 3, 4, 5],
    columns=virtue_names,
    fill_value=0
)

heatmap_data.index = [
    "1st",
    "2nd",
    "3rd",
    "4th",
    "5th"
]

#################################################################
# heatmap

plt.figure(figsize=(11, 6))

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt="d",
    cmap="YlOrRd",
    linewidths=0.5,
    cbar_kws={
        "label": "Number of Interviews"
    }
)

plt.title(
    "Frequency of Virtue Foundation Rankings Across Interviews"
)

plt.xlabel("Virtue Foundation")
plt.ylabel("Virtue Ranking")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "virtue_ranking_frequency_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

heatmap_data.to_csv(
    OUTPUT_DIR / "virtue_ranking_frequency.csv"
)

print("\nInterview ranking frequencies:")
print(heatmap_data)

print("\nHeatmap saved successfully.")
