**The structure of the project**
1. Raw data source: folder `raw_data_500_pdfs`
2. Evaluation, for testing retrieval process.
3. Codings `src`
 * folder `data_process`, for pdf to vectors
 * folder `data_analysis`, for categorical to numerical data and basic analysis
 * folder `data_retrieval`, for semantic search with user input query
 * folder `LLM`, for applying LLM to local computer usage
 * folder `RAG`, for generating LLM results
4. `app.py` which is for streamlit interface
5. `main.py` which is for whole project runing entrance
6. `questions.py` has some testing IR questions for streamlit.

---
- Missing `adst_0146.pdf, adst_0190.pdf, adst_0240.pdf`, no marker can be found on these 3 pdf files
- Failed to fetch data on these 7 pdf files, `adst_0088, adst_0122, adst_0164, adst_0186, adst_0236, adst_0412, adst_0499`

---
**1. How to run this project**
- install packages in `requirements.txt` file
- go to root of `main.py`, run each step and build the IR
- go to root of `app.py`, execute `streamlit run app.py` to build the streamlit user interface and can play with it.

---
**2. How to run evaluation**
- go to root, then execute `python -m evaluation.evaluate_retrieval `

---
**3. How to run moral analysis**
- go to `moral_profiling` folder, follow the steps in this folder and execute the script.