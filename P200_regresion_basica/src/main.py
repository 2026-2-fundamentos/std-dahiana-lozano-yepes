from pathlib import Path
import pickle

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "auto_mpg.csv"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path).dropna().reset_index(drop=True)
    X = df.drop(columns=["MPG"])
    y = df["MPG"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    numeric_features = [
        "Cylinders",
        "Displacement",
        "Horsepower",
        "Weight",
        "Acceleration",
        "Model Year",
    ]
    categorical_features = ["Origin"]

    features_preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            (
                "cat",
                OneHotEncoder(drop="first", handle_unknown="ignore"),
                categorical_features,
            ),
        ]
    )

    flexible_features_preprocessor = Pipeline(
        steps=[
            ("base", features_preprocessor),
            ("poly", PolynomialFeatures(degree=2, include_bias=False)),
        ]
    )

    linear_flexible_model = Pipeline(
        steps=[
            ("preprocessor", flexible_features_preprocessor),
            ("regressor", LinearRegression()),
        ]
    )

    mlp = Pipeline(
        steps=[
            ("preprocessor", features_preprocessor),
            (
                "regressor",
                MLPRegressor(
                    hidden_layer_sizes=(64, 64),
                    max_iter=1500,
                    random_state=42,
                ),
            ),
        ]
    )

    features_preprocessor.fit(X_train)
    flexible_features_preprocessor.fit(X_train)
    linear_flexible_model.fit(X_train, y_train)
    mlp.fit(X_train, y_train)

    rows = []
    for name, model in [
        ("linear_flexible_model", linear_flexible_model),
        ("mlp", mlp),
    ]:
        preds = model.predict(X_test)
        rows.append(
            {
                "model": name,
                "mae": float(mean_absolute_error(y_test, preds)),
                "rmse": float(mean_squared_error(y_test, preds) ** 0.5),
                "r2": float(r2_score(y_test, preds)),
            }
        )

    pd.DataFrame(rows).to_csv(output_dir / "model_comparison.csv", index=False)

    artifacts = {
        "features_preprocessor.pkl": features_preprocessor,
        "flexible_features_preprocessor.pkl": flexible_features_preprocessor,
        "linear_flexible_model.pkl": linear_flexible_model,
        "mlp.pkl": mlp,
    }
    for filename, obj in artifacts.items():
        with (output_dir / filename).open("wb") as file:
            pickle.dump(obj, file)


if __name__ == "__main__":
    main()
