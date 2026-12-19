# Doc Q&A: Ask a PDF, Get a Cited Answer

A small web app that answers questions about a PDF document and cites the page for every answer. Built with Python, Streamlit, and Claude.

**Live app:** https://questiongenie.streamlit.app/#document-q-and-a-with-citations

## What it does

1. Upload a PDF, such as a company annual report.
2. Ask a question in plain English.
3. The app finds the most relevant pages and sends them to Claude.
4. Claude answers using only those pages and cites the page numbers. If the answer isn't in the document, it says so instead of guessing.

## How it works

This is a Retrieval-Augmented Generation (RAG) setup:

- **Load:** `pypdf` extracts the text from each page.
- **Retrieve:** a keyword search ranks the pages by how often they contain the words in the question. Rare words count more than common ones.
- **Generate:** Claude receives the top pages and the question, with rules to use only those pages and cite them.

## Evaluation

I tested the app on questions about Costco's 10-K for the fiscal year ended August 30, 2026, downloaded from SEC EDGAR.

| Test | First run | After fixes |
|---|---|---|
| 10 basic questions (sales, cover page, tax rate, stock price refusal) | 90% (9/10) | Not re-run |
| 10 harder questions (membership fees, cardholders, net income, tariffs, refusal) | 80% (8/10) | 100% (10/10) |

**Problems found and fixed:**
1. **Search missed key pages.** Common words like "fiscal" and "number" pulled in the wrong pages. Fix: weight rare words more heavily, and ignore generic words.
2. **Answers ignored the page-citation rule.** Fix: the rules now require a page number for every fact.
3. **Cardholder and tariff answers were "not found."** The search found the page, but a 1,000-character chunk split the table. Fix: send the AI the full text of the top matching pages.

**Limitations:**
- The test set is small (20 questions across two tests), and answers are checked by keyword, not by a human reading each one.
- Results can vary between runs. Each score here is from one run.
- Search is keyword-based. It doesn't understand meaning, so a question worded very differently from the document may miss the right page.

## Run it yourself

1. Add your Anthropic API key in Streamlit's Secrets settings as `ANTHROPIC_API_KEY = "your-key"`.
2. Install the requirements: `pip install -r requirements.txt`
3. Run: `streamlit run app.py`
4. Upload a PDF and ask a question.

## Files

- `app.py`: the Streamlit app
- `requirements.txt`: the Python packages it needs
- `notebook.ipynb`: the Colab notebook where the search and tests were built
