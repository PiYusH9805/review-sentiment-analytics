# Review sentiment analytics

Turn HTML testimonials or a CSV export into a local HTML report, review-level labels and topic counts.

## Quick start

Use Python 3.11 or 3.12. Run these commands in the cloned repository. The demo needs no external dataset.

```bash
git clone https://github.com/PiYusH9805/review-sentiment-analytics.git
cd review-sentiment-analytics
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux or macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
```

Activate the environment with the command for your OS before installing dependencies. The entry point is **main.py** and the tests are in **test_main.py**. Generated files stay in **outputs/**.

## Analyze reviews

```bash
python main.py data/platform_testimonials.csv
python main.py sample.html --selector blockquote
python main.py https://example.org/reviews --selector ".review p"
```

Replace the example URL with a permitted public page and inspect its HTML to pick the CSS selector. The collector reads static HTML only. For CSV input, supply a UTF-8 file with a `review` column. Reviewer names are ignored. Blank entries and case-insensitive duplicates are removed. Keep raw text and exports private.

Open **outputs/report.html** in a browser. Each run replaces this report, **outputs/summary.json** and **outputs/reviews.csv**. The four offline examples produce two positive, one neutral and one negative review. Support appears in both a positive and a negative review, so read those comments before changing a course.

## Model choice

The fast default counts positive and negative words and handles simple “not” negation. Neutral can mean the vocabulary missed an opinion. The supplied course CSV produced six positive and six neutral labels across twelve unique reviews with this baseline. This small testimonial sample cannot measure general student satisfaction.

For the notebook's optional [Cardiff NLP RoBERTa model](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest), run:

```bash
python -m pip install -r nlp.txt
python main.py data/platform_testimonials.csv --neural
```

The first run downloads model weights. Long inputs are truncated. Topic matching uses keywords and assigns the overall review label to each matching topic. Mixed opinions, sarcasm and multilingual reviews need manual checks.

## Background

Adapted from a PW Skills course exercise. The implementation separates the runnable demo from private course materials and datasets.
