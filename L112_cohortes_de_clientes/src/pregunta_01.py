from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "sales.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path, usecols=["CustomerID", "OrderDate"])
    order_month = pd.to_datetime(df["OrderDate"]).dt.to_period("M")
    df["order_month"] = order_month
    df["cohort_period"] = df.groupby("CustomerID")["order_month"].transform("min")
    df["cohort_month"] = df["cohort_period"].astype(str)
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_period"].dt.year) * 12
        + (df["order_month"].dt.month - df["cohort_period"].dt.month)
    )

    retention = (
        df.groupby(["cohort_month", "period_index"], as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "active_customers"})
        .sort_values(["cohort_month", "period_index"])
        .reset_index(drop=True)
    )

    cohort_sizes = (
        retention.loc[retention["period_index"] == 0, ["cohort_month", "active_customers"]]
        .rename(columns={"active_customers": "cohort_size"})
    )
    retention = retention.merge(cohort_sizes, on="cohort_month", how="left")
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )
    retention = retention[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    retention.to_csv(output_dir / "cohort_retention.csv", index=False)

    heatmap_data = (
        retention.pivot(
            index="cohort_month",
            columns="period_index",
            values="retention_rate",
        )
        * 100.0
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    cmap = plt.get_cmap("YlGnBu").copy()
    cmap.set_bad(color="white")
    masked = np.ma.masked_invalid(heatmap_data.to_numpy(dtype=float))
    im = ax.imshow(masked, cmap=cmap, aspect="auto", vmin=0, vmax=100)

    ax.set_xticks(range(len(heatmap_data.columns)))
    ax.set_xticklabels([str(col) for col in heatmap_data.columns])
    ax.set_yticks(range(len(heatmap_data.index)))
    ax.set_yticklabels(heatmap_data.index.tolist())
    ax.set_xlabel("Período (meses desde primera compra)")
    ax.set_ylabel("Cohorte")
    ax.set_title("Retención de clientes por cohorte (%)")

    for i in range(heatmap_data.shape[0]):
        for j in range(heatmap_data.shape[1]):
            value = heatmap_data.iloc[i, j]
            if pd.notna(value):
                text_color = "white" if value >= 55 else "black"
                ax.text(
                    j,
                    i,
                    f"{value:.1f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=9,
                )

    fig.colorbar(im, ax=ax, label="Retención (%)")
    fig.tight_layout()
    fig.savefig(output_dir / "cohort_retention_heatmap.png", dpi=150)
    plt.close(fig)

    return retention
