# Target Explorer

A small tool and analysis exploring the evidence behind drug targets in multiple sclerosis, using the Open Targets Platform.

## The question

Open Targets gives every gene an association score for a disease. Looking at the data, that ranking is dominated by genes with strong existing clinical evidence. So the question is whether changing the ranking to use the non-clinical sources can surface anything useful.

## The result

![Clustering of MS targets](docs/targets.png)

Genes with strong existing clinical evidence, separated from the rest.

## What I found

- The default association score is dominated by `clinical_precedence`, so the top of the ranking is mostly genes that already have a drug against them, approved or still in trials.
- Ranking by literature instead brings up a different set of genes, but they are mainly biomarkers (NEFL, GFAP) or targets that were tried and failed (TNF). It narrows 300 genes down to about 19 worth a human look, which is not a discovery.
- Clustering on the two usable evidence sources separates 15 genes from the other 285. K-Means separated the targets mainly by the strength of existing clinical evidence, rather than identifying new therapeutic targets. That is a real split, but not a new one: the data already recorded it.
- Comparing four diseases shows the evidence available for MS is unusually thin: 4 sources, against 13 for Alzheimer's, 14 for Parkinson's and 8 for rheumatoid arthritis. MS has no genetic evidence at all (`gwas_credible_sets` = 0) while all three others do, which supports the idea that the gap comes from querying a subtype rather than from the platform.

![Evidence sources per disease](docs/sources.png)

- A model trained on the non-clinical evidence predicts which genes already have a drug with a ROC-AUC of 0.76 on a random split. Most of that signal is literature, so the model is partly measuring how much attention a gene has had.
- Held out completely, the same model scores 0.26 on MS, which is worse than random. In MS the best studied genes are biomarkers rather than drug targets, so the rule the model learned is inverted there. A single random split would have hidden this.
- The metric misled me once. Using all four sources, k=2 scored 0.904 on the silhouette score, which looked excellent. Plotting the clusters showed the model had isolated a single gene (HNRNPA1) with a rare evidence type. I dropped the two near-empty columns and re-ran. The lesson is to plot the clusters and not trust the score on its own.

## What's in the repo

- `backend/fetch.py` — fetches the data for one disease from the Open Targets Platform API and saves it as JSON. It takes the disease identifier on the command line, so any disease can be fetched without touching the code.
- `backend/transform.py` — flattens the nested JSON into a table that can be ranked and analysed.
- `backend/app.py` — a small FastAPI service with endpoints to search a disease and read its associated targets.
- `backend/test_transform.py`, `backend/test_app.py` — tests, so a change that breaks the data shaping or the API is noticed.
- `backend/analysis.ipynb` — the exploratory analysis: what the association score is made of, and how the evidence compares across four diseases.
- `backend/model.ipynb` — a model that tries to predict which genes already have a drug from the other evidence, with a random split and a leave-one-disease-out test.

## How to run it

```bash
git clone https://github.com/amir-soleymani/target-explorer.git
cd target-explorer/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python fetch.py MONDO_0005314   # saves backend/data/MONDO_0005314_targets.json
uvicorn app:app --reload        # API docs at http://127.0.0.1:8000/docs
pytest                          # runs the tests
```

`MONDO_0005314` is relapsing-remitting multiple sclerosis, the disease the notebook is built around. The last section of the notebook compares it with three other diseases, so those have to be fetched too:

```bash
python fetch.py MONDO_0004975   # Alzheimer's disease
python fetch.py MONDO_0021095   # Parkinson's disease
python fetch.py MONDO_0008383   # rheumatoid arthritis
```

Any other disease works the same way, and `--size` sets how many targets to download (300 by default):

```bash
python fetch.py EFO_0000249 --size 500
```

The `data/` folder is gitignored, so there is no data after cloning. Run `fetch.py` first, or the notebook fails on its first cell.

Then open `backend/analysis.ipynb` and `backend/model.ipynb`, and select the `.venv` interpreter as the kernel. Both notebooks need all four diseases fetched.

## Technology

Python, FastAPI, Pandas, scikit-learn, Matplotlib, pytest, Ruff.

## Limitations

- Only four evidence sources carry data for this disease. Comparing it with three other diseases supports the idea that this is because the query uses a subtype (relapsing-remitting multiple sclerosis), but I could not confirm it directly: there is no parent "multiple sclerosis" term in this version of the platform.
- The comparison counts the sources present among the top 300 targets of each disease, so rarer sources could exist further down each list.
- Of those four, only two hold enough data to work with.
- The clustering returns two groups that were already known, rather than providing a new finding.

## Data

All data comes from the [Open Targets Platform](https://platform.opentargets.org/), used through its public GraphQL API. The platform's data is released under CC0.

## How this was built

I wrote all the code by hand, without AI coding assistants. I used an AI assistant as a tutor: to explain concepts, review what I had written and help me debug.