from pathlib import Path

import pandas as pd

DISCOUNT_BANDS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _classify_discount(discount: float) -> str:
    if discount == 0:
        return "0%"
    if discount <= 0.05:
        return "1%-5%"
    if discount <= 0.10:
        return "6%-10%"
    return "más de 10%"


def _summarize_group(df: pd.DataFrame) -> pd.Series:
    lines = int(len(df))
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    loss_mask = df["Profit"] < 0
    loss_lines = int(loss_mask.sum())
    lost_profit = float(-df.loc[loss_mask, "Profit"].sum())
    return pd.Series(
        {
            "lines": lines,
            "sales": sales,
            "profit": profit,
            "profit_margin": profit / sales if sales else 0.0,
            "loss_line_rate": loss_lines / lines if lines else 0.0,
            "lost_profit": lost_profit,
        }
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    base_dir = Path(__file__).resolve().parents[1]
    input_path = base_dir / "data" / "superstore_orders.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path, sep=";", decimal=",", encoding="utf-8-sig")
    df["discount_band"] = pd.Categorical(
        df["Discount"].map(_classify_discount),
        categories=DISCOUNT_BANDS,
        ordered=True,
    )

    total_lines = int(len(df))
    total_orders = int(df["Order ID"].nunique())
    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    loss_mask = df["Profit"] < 0
    loss_lines = int(loss_mask.sum())
    total_lost_profit = float(-df.loc[loss_mask, "Profit"].sum())

    profitability_summary = pd.DataFrame(
        [
            {
                "lines": total_lines,
                "orders": total_orders,
                "sales": total_sales,
                "profit": total_profit,
                "profit_margin": total_profit / total_sales,
                "loss_lines": loss_lines,
                "loss_line_rate": loss_lines / total_lines,
                "lost_profit": total_lost_profit,
            }
        ]
    )

    discount_summary = (
        df.groupby("discount_band", observed=False)
        .apply(_summarize_group, include_groups=False)
        .reset_index()
    )
    discount_summary["lines"] = discount_summary["lines"].astype(int)
    discount_summary["discount_band"] = discount_summary["discount_band"].astype(str)

    segments = (
        df.groupby(["Customer Segment", "Product Category"])
        .apply(_summarize_group, include_groups=False)
        .reset_index()
    )
    segments["lines"] = segments["lines"].astype(int)
    priority_segments = (
        segments.loc[segments["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
        .reset_index(drop=True)
    )

    profitability_summary.to_csv(output_dir / "profitability_summary.csv", index=False)
    discount_summary.to_csv(output_dir / "discount_summary.csv", index=False)
    priority_segments.to_csv(output_dir / "priority_segments.csv", index=False)

    return profitability_summary, discount_summary, priority_segments
