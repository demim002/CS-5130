import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from src.data_analysis.config import df_docs, df_qa



'''
basic visualization for Q&As
'''
def visual_qa():

    #***********************************************
    # 1. Display average question and answer lengths
    #***********************************************

    length_comparison = pd.DataFrame({
        "Type": ["Question", "Answer"],
        "Average Length": [
            df_qa["question_length"].mean(),
            df_qa["answer_length"].mean()
        ]
    })

    plt.figure(figsize=(7, 5))

    sns.barplot(
        data=length_comparison,
        x="Type",
        y="Average Length"
    )

    plt.title("Average Question vs Answer Length")
    plt.ylabel("Average Length (Characters)")
    plt.tight_layout()
    plt.show()



    # Combine both DataFrames for additional exploration
    df_merged = df_qa.merge(
        df_docs[["document_id", "interview_year"]],
        on="document_id",
        how="left"
    )


    #********************************************
    # 2. Display average answer length over time
    #********************************************

    yearly_answers = (
        df_merged.groupby("interview_year")["answer_length"]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(12, 5))

    sns.lineplot(
        data=yearly_answers,
        x="interview_year",
        y="answer_length",
        marker="o"
    )

    plt.title("Average Answer Length Over Time")
    plt.xlabel("Interview Year")
    plt.ylabel("Average Answer Length")
    plt.tight_layout()
    plt.show()



    #*********************************************
    # 3. Display average question length over time
    #*********************************************

    yearly_questions = (
        df_merged.groupby("interview_year")["question_length"]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(12, 5))

    sns.lineplot(
        data=yearly_questions,
        x="interview_year",
        y="question_length",
        marker="o"
    )

    plt.title("Average Question Length Over Time")
    plt.xlabel("Interview Year")
    plt.ylabel("Average Question Length")
    plt.tight_layout()
    plt.show()