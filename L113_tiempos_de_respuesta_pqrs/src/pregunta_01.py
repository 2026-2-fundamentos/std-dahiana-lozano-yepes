from pathlib import Path

import numpy as np
import pandas as pd

BUSINESS_DAYS_LIMIT = 15
DAYS_OF_WEEK = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def _load_channel(path: Path, channel_name: str) -> pd.DataFrame:
    df = pd.read_csv(path).drop_duplicates().copy()
    df["channel"] = channel_name
    return df


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    letter_df = _load_channel(data_dir / "historical_requests_letter.csv.gz", "letter")
    web_df = _load_channel(data_dir / "historical_requests_web.csv.gz", "web")
    df = pd.concat([letter_df, web_df], ignore_index=True)

    in_dates = pd.to_datetime(df["in_date"])
    out_dates = pd.to_datetime(df["out_date"], errors="coerce")
    answered_mask = out_dates.notna()

    df["year"] = in_dates.dt.year
    df["answered"] = answered_mask
    df["pending"] = ~answered_mask
    df["calendar_days"] = np.nan
    df["business_days"] = np.nan

    if answered_mask.any():
        answered_in = in_dates.loc[answered_mask].to_numpy(dtype="datetime64[D]")
        answered_out = out_dates.loc[answered_mask].to_numpy(dtype="datetime64[D]")
        df.loc[answered_mask, "calendar_days"] = (answered_out - answered_in).astype(int)
        df.loc[answered_mask, "business_days"] = np.busday_count(
            answered_in + np.timedelta64(1, "D"),
            answered_out + np.timedelta64(1, "D"),
        )

    df["on_time"] = answered_mask & (df["business_days"] <= BUSINESS_DAYS_LIMIT)

    channel_summary = (
        df.groupby("channel", as_index=False)
        .agg(
            requests=("channel", "size"),
            answered=("answered", "sum"),
            pending=("pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .sort_values("channel")
        .reset_index(drop=True)
    )

    yearly_summary = (
        df.groupby(["year", "channel"], as_index=False)
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .sort_values(["year", "channel"])
        .reset_index(drop=True)
    )

    df["day_name"] = pd.Categorical(
        df["day_name"],
        categories=DAYS_OF_WEEK,
        ordered=True,
    )
    entry_day_summary = (
        df.groupby("day_name", observed=False, as_index=False)
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .sort_values("day_name")
        .reset_index(drop=True)
    )
    entry_day_summary["day_name"] = entry_day_summary["day_name"].astype(str)

    channel_summary.to_csv(output_dir / "channel_summary.csv", index=False)
    yearly_summary.to_csv(output_dir / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(output_dir / "entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
