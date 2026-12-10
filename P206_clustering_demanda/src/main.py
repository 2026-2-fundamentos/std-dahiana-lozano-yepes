from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


def main():
    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "demanda_comercial.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path).dropna().reset_index(drop=True)
    hour_cols = [f"H{hour:02d}" for hour in range(1, 25)]

    days_df = df.copy()
    days_df["daily_total"] = days_df[hour_cols].sum(axis=1)
    days_df["daily_mean"] = days_df[hour_cols].mean(axis=1)
    days_df.to_csv(output_dir / "demanda-comercial-dias.csv", index=False)

    profiles = df[hour_cols].div(df[hour_cols].sum(axis=1), axis=0)

    selection_rows = []
    for k in range(2, 11):
        km = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = km.fit_predict(profiles)
        selection_rows.append(
            {
                "k": k,
                "inertia": float(km.inertia_),
                "silhouette_score": float(silhouette_score(profiles, labels)),
            }
        )
    selection_df = pd.DataFrame(selection_rows)
    selection_df.to_csv(output_dir / "cluster-selection.csv", index=False)

    best_k = int(selection_df.loc[selection_df["silhouette_score"].idxmax(), "k"])
    final_km = KMeans(n_clusters=best_k, n_init=10, random_state=42)
    clusters_df = df.copy()
    clusters_df["cluster"] = final_km.fit_predict(profiles)
    clusters_df.to_csv(output_dir / "demanda-comercial-clusters.csv", index=False)

    cluster_profiles = (
        clusters_df.groupby("cluster", as_index=False)[hour_cols].mean()
    )
    cluster_profiles.to_csv(output_dir / "perfil-recibido.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5))
    mean_profile = df[hour_cols].mean()
    ax.plot(range(1, 25), mean_profile.values, marker="o")
    ax.set_xlabel("Hora")
    ax.set_ylabel("Demanda")
    ax.set_title("Demanda Comercial Promedio por Hora")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "demanda-comercial.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    for idx in range(min(10, len(df))):
        ax.plot(range(1, 25), df.loc[idx, hour_cols].values, alpha=0.7)
    ax.set_xlabel("Hora")
    ax.set_ylabel("Demanda")
    ax.set_title("Patrones Ejemplo de Demanda Comercial")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "demanda-comercial-patrones-ejemplo.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    for _, row in cluster_profiles.iterrows():
        ax.plot(
            range(1, 25),
            row[hour_cols].values,
            marker="o",
            label=f"Cluster {int(row['cluster'])}",
        )
    ax.set_xlabel("Hora")
    ax.set_ylabel("Demanda")
    ax.set_title("Perfiles Promedio por Cluster")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "demanda-comercial-perfiles.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
