"""Analyze public testimonials or a local review export."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup


def read(source, selector):
    if source.startswith(("https://", "http://")):
        import requests
        response = requests.get(source, timeout=15)
        response.raise_for_status()
        html = response.content
    elif source.lower().endswith(".csv"):
        with open(source, encoding="utf-8-sig", newline="") as stream:
            return [row["review"] for row in csv.DictReader(stream)]
    else:
        html = Path(source).read_bytes()
    return [node.get_text(" ", strip=True)
            for node in BeautifulSoup(html, "html.parser").select(selector)]


def clean(rows):
    unique = {}
    for row in rows:
        text = " ".join((row or "").split())
        if text:
            unique.setdefault(text.casefold(), text)
    return list(unique.values())


def baseline(text):
    tokens = re.findall(r"[a-z]+", text.lower())
    good = {"clear", "excellent", "helpful", "good", "great", "amazing", "useful"}
    bad = {"slow", "confusing", "bad", "poor", "terrible", "boring", "unclear"}
    score = sum((int(t in good) - int(t in bad)) *
                (-1 if i and tokens[i-1] == "not" else 1) for i, t in enumerate(tokens))
    return "positive" if score > 0 else "negative" if score < 0 else "neutral"


def analyze(rows, neural=False, out=Path("outputs")):
    reviews = clean(rows)
    if not reviews:
        raise ValueError("No reviews found. Check the CSS selector or CSV review column.")
    if neural:
        from transformers import pipeline
        model = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
        labels = [x["label"].lower() for x in model(reviews, truncation=True, max_length=512)]
    else:
        labels = list(map(baseline, reviews))
    counts = Counter(labels)
    themes = {}
    for topic, pattern in {"teaching": r"teach\w*|lesson\w*|explain\w*",
                           "practice": r"projects?|examples?|exercises?",
                           "support": r"support|reply|response"}.items():
        themes[topic] = dict(Counter(label for text, label in zip(reviews, labels)
                                    if re.search(r"\b(" + pattern + r")\b", text, re.I)))
    out.mkdir(exist_ok=True, parents=True)
    report = dict(engine="RoBERTa" if neural else "word list", total=len(reviews),
                  counts=dict(counts), themes=themes)
    (out / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    with (out / "reviews.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["review", "sentiment"])
        for text, label in zip(reviews, labels):
            writer.writerow(["'" + text if text.startswith(("=", "+", "-", "@")) else text, label])
    bars = "".join(f"<p>{label} <meter max='{len(reviews)}' value='{counts[label]}'></meter> "
                   f"{counts[label]} ({counts[label]/len(reviews):.1%})</p>"
                   for label in ("positive", "neutral", "negative"))
    topics = "".join(f"<li>{name}: {values.get('negative', 0)} negative out of "
                     f"{sum(values.values())} mentions</li>" for name, values in themes.items())
    (out / "report.html").write_text(
        "<meta charset='utf-8'><title>Feedback overview</title>"
        "<style>body{font:18px system-ui;max-width:680px;margin:6% auto;color:#163348}"
        "meter{width:45%}li{line-height:2}</style>"
        f"<h1>{len(reviews)} unique reviews</h1><p>Method: {report['engine']}</p>"
        + bars + "<h2>Topics to investigate</h2><ul>" + topics + "</ul>", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", default="sample.html")
    parser.add_argument("--selector", default='blockquote, p[style*="font-weight: 300"][style*="text-align: left"]')
    parser.add_argument("--neural", action="store_true")
    args = parser.parse_args()
    print(analyze(read(args.source, args.selector), args.neural))