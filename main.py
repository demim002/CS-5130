

def main():

    #-----------------------------------
    # Step 1: data process with 500 pdfs
    #-----------------------------------
    '''ONLY RUN THIS ONCE to build the json file and chroma_db'''
    # from src.data_process.pipeline import process_all_pdfs
    # process_all_pdfs() 


    #-----------------------------------------------
    # Step 2: display some visualizations, docs & qa
    #-----------------------------------------------
    '''Can run this step when step 1 is done'''
    # from src.data_analysis.visualization_docs_03 import visual_docs
    # from src.data_analysis.visualization_qa_04 import visual_qa
    # visual_docs()
    # visual_qa()


    #----------------------------------------
    # Step 3: check the qa count 0 situations
    #----------------------------------------
    '''Execute this step when step 2 is done'''
    # from src.data_analysis.config import df_docs
    # count = (df_docs["qa_count"] == 0).sum() # count no Q&As lists
    # print("\nCount No Q&As:",count)
    # ids = df_docs.loc[df_docs["qa_count"] == 0, "document_id"] # no Q&As lists ids
    # print("\nNo Q&As lists:")
    # print(ids.to_string(index=False))

    
    #-----------------------------------------
    # Step 4: build the retrieval query
    #-----------------------------------------
    '''Can execute IR after step 1 is done'''
    # from src.RAG.pipeline import rag_query
    # question1 = "What motivated American diplomats to pursue careers in international development?"
    # question2 = "What challenges did American diplomats encounter during the Cold War?"
    # answer, _ = rag_query(question2, top_k=5)
    # print(answer)


    print("completed!")

if __name__ == "__main__":
    main()
