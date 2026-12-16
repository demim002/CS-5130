
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


############################################
# Settings

INPUT_FILE = "data/analysis/hierarchical_clustering/clustered_interviews.csv"

OUTPUT_DIR = "data/analysis/hierarchical_clustering/virtue_distributions"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# Expected virtue foundations
VIRTUE_ORDER = [
    "care",
    "fairness",
    "loyalty",
    "authority",
    "sanctity"
]


##################################################################
# Load Data

print("Loading clustered interviews...")

df = pd.read_csv(INPUT_FILE)

print("Total interviews:", len(df))

print("\nAvailable columns:")
print(df.columns.tolist())


################################################################
# clean

# Remove rows without cluster or virtue information
df = df.dropna(
    subset=["cluster", "highest_virtue_foundation"]
).copy()

# Normalize virtue names
df["highest_virtue_foundation"] = (
    df["highest_virtue_foundation"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# Convert cluster labels to integers
df["cluster"] = df["cluster"].astype(int)

# Keep expected virtue foundations that are present
observed_virtues = df["highest_virtue_foundation"].unique()

virtues = [
    virtue for virtue in VIRTUE_ORDER
    if virtue in observed_virtues
]

virtues += [
    virtue for virtue in sorted(observed_virtues)
    if virtue not in virtues
]

clusters = sorted(df["cluster"].unique())

print("\nClusters:", clusters)
print("Virtue foundations:", virtues)


counts = pd.crosstab(
    df["cluster"],
    df["highest_virtue_foundation"]
)

# Ensure all virtue columns appear in a consistent order
counts = counts.reindex(
    index=clusters,
    columns=virtues,
    fill_value=0
)

print("\n" + "=" * 60)
print("VIRTUE FOUNDATION COUNTS")
print("=" * 60)

print(counts)


# Save counts
counts.to_csv(
    os.path.join(OUTPUT_DIR, "virtue_counts.csv")
)


#################################################################
# Bar chart

print("\nGenerating grouped bar chart...")

ax = counts.plot(
    kind="bar",
    figsize=(12, 7),
    width=0.8
)

ax.set_title(
    "Virtue Foundation Counts by Cluster",
    fontsize=16
)

ax.set_xlabel("Cluster", fontsize=12)

ax.set_ylabel("Number of Interviews", fontsize=12)

ax.set_xticklabels(
    [f"Cluster {c}" for c in clusters],
    rotation=0
)

ax.legend(
    title="Virtue Foundation",
    bbox_to_anchor=(1.02, 1),
    loc="upper left"
)

ax.grid(
    axis="y",
    alpha=0.3
)

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "virtue_counts_by_cluster.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()

plt.close()


###################################################################
# Cluster summary

print("\n" + "=" * 60)
print("CLUSTER SUMMARY")
print("=" * 60)

for cluster in clusters:

    cluster_data = df[df["cluster"] == cluster]

    print(f"\nCLUSTER {cluster}")
    print("-" * 40)

    print("Total interviews:", len(cluster_data))

    distribution = (
        cluster_data["highest_virtue_foundation"]
        .value_counts()
    )

    for virtue in virtues:

        count = distribution.get(virtue, 0)

        percentage = (
            count / len(cluster_data) * 100
            if len(cluster_data) > 0 else 0
        )

        print(
            f"{virtue.capitalize():12} "
            f"{count:4} interviews "
            f"({percentage:.2f}%)"
        )

    if len(distribution) > 0:

        most_common = distribution.idxmax()

        print("\nMost common foundation:", most_common.capitalize())


########################################################################
# Complete summary

print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)

print("\nOutput directory:", OUTPUT_DIR)

print("\nGenerated files:")
print("- virtue_counts.csv")
print("- virtue_percentages.csv")
print("- virtue_counts_by_cluster.png")
print("- virtue_percentages_by_cluster.png")
print("- virtue_distribution_heatmap.png")
