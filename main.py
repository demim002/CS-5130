from src.data_process.pipeline import process_all_pdfs
#from src.data_analysis.visualization_docs_03 import visual_docs
#from src.data_analysis.visualization_qa_04 import visual_qa


def main():

    #************************************
    # Step 1: run the data process step
    #************************************
    # ONLY run this ONCE to build the json file and chroma_db, then common it
    #process_all_pdfs() 


    #*******************************************
    # Step 2: display some visualizations - docs
    #*******************************************
    # visual_docs()

    #******************************************
    # Step 3: display some visualizations - qa
    #******************************************
    # visual_qa()

    print("\nCompleted")



if __name__ == "__main__":
    main()
