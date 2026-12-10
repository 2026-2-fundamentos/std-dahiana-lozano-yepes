import json
from pathlib import Path
import pickle

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "sentences.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path).dropna(subset=["phrase", "target"])
    X_train, X_test, y_train, y_test = train_test_split(
        df["phrase"],
        df["target"],
        test_size=0.2,
        random_state=42,
        stratify=df["target"],
    )

    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = LogisticRegression(max_iter=1000, random_state=42)
    clf.fit(X_train_vec, y_train)
    y_pred = clf.predict(X_test_vec)

    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1_macro": float(f1_score(y_test, y_pred, average="macro")),
    }

    with (output_dir / "vectorizer.pkl").open("wb") as file:
        pickle.dump(vectorizer, file)
    with (output_dir / "clf.pkl").open("wb") as file:
        pickle.dump(clf, file)
    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
