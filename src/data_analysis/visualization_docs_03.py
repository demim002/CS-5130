import matplotlib.pyplot as plt
import seaborn as sns

from src.data_analysis.config import df_docs



'''
basic visualization for all documents
'''
def visual_docs():

    #************************************
    # 1. Display interview times per year
    #************************************

    plt.figure(figsize=(12, 5))

    ax = sns.countplot(
        data=df_docs,
        x="interview_year",
        order=sorted(df_docs["interview_year"].dropna().unique())
    )

    # Add numbers on top of the bars
    ax.bar_label(ax.containers[0], padding=3)

    plt.title("Number of Interviews per Year")
    plt.xlabel("Interview Year")
    plt.ylabel("Number of Interviews")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


    #************************************
    # 2. Display Q&A Pairs per Interview
    #************************************

    plt.figure(figsize=(10, 5))

    ax = sns.histplot(
        data=df_docs,
        x="qa_count",
        bins=30,
        kde=True
    )

    # Add numbers on top of the bars
    ax.bar_label(ax.containers[0], padding=3)

    plt.title("Distribution of Q&A Pairs per Interview")
    plt.xlabel("Number of Q&A Pairs")
    plt.ylabel("Number of Interviews")
    plt.tight_layout()
    plt.show()


    #*************************************
    # 3. Display average Q&A pairs by year
    #*************************************

    yearly_qa = df_docs.groupby("interview_year")["qa_count"].mean().reset_index()

    plt.figure(figsize=(12, 5))

    sns.lineplot(
        data=yearly_qa,
        x="interview_year",
        y="qa_count",
        marker="o"
    )

    plt.title("Average Number of Q&A Pairs per Year")
    plt.xlabel("Interview Year")
    plt.ylabel("Average Q&A Count")
    plt.tight_layout()
    plt.show()