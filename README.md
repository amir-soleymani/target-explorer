# Target Explorer

A small tool and analysis exploring the evidence behind drug targets in multiple sclerosis, using the Open Targets Platform.

## The question

Open Targets gives every gene an association score for a disease. Looking at the data, that ranking is dominated by genes that already have drugs against them. So the question is whether changing the ranking to use the non-clinical sources can surface anything useful.

## The result

![Clustering of MS targets](docs/targets.png)

Genes that already have a drug against them, separated from those that do not.

## What I found

- The default association score is dominated by `clinical_precedence`, so the top of the ranking is mostly genes that already have approved drugs.
- Ranking by literature instead brings up a different set of genes, but they are mainly biomarkers (NEFL, GFAP) or targets that were tried and failed (TNF). It narrows 300 genes down to about 19 worth a human look, which is not a discovery.
- Clustering on the two usable evidence sources cleanly separates the 15 drugged genes from the other 285. That is a real split, but not a new one: the data already recorded it.
- The metric misled me once. Using all four sources, k=2 scored 0.904 on the silhouette score, which looked excellent. Plotting the clusters showed the model had isolated a single gene (HNRNPA1) with a rare evidence type. I dropped the two near-empty columns and re-ran. The lesson is to plot the clusters and not trust the score on its own.

## What's in the repo

- `backend/fetch.py` — fetches the data from the Open Targets Platform API and saves it as JSON.
- `backend/transform.py` — flattens the nested JSON into a table that can be ranked and analysed.
- `backend/app.py` — a small FastAPI service with endpoints to search a disease and read its associated targets.
- `backend/test_transform.py`, `backend/test_app.py` — tests, so a change that breaks the data shaping or the API is noticed.
- `backend/analysis.ipynb` — the analysis and the findings.

## How to run it

```bash
git clone https://github.com/amir-soleymani/target-explorer.git
cd target-explorer/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python fetch.py           # downloads the data into backend/data/
uvicorn app:app --reload  # API docs at http://127.0.0.1:8000/docs
pytest                    # runs the tests
```

The `data/` folder is gitignored, so there is no data after cloning. Run `fetch.py` first, or the notebook fails on its first cell.

Then open `backend/analysis.ipynb` and select the `.venv` interpreter as the kernel.

## Technology

Python, FastAPI, Pandas, scikit-learn, Matplotlib, pytest.

## Limitations

- Only four evidence sources carry data for this disease, most likely because the query uses a subtype (relapsing-remitting multiple sclerosis) rather than the whole family of multiple sclerosis terms.
- Of those four, only two hold enough data to work with.
- The clustering returns two groups that were already known, rather than providing a new finding.

## Data

All data comes from the [Open Targets Platform](https://platform.opentargets.org/), used through its public GraphQL API. The platform's data is released under CC0.

## How this was built

I wrote all the code by hand, without AI coding assistants. I used an AI assistant as a tutor: to explain concepts, review what I had written and help me debug.