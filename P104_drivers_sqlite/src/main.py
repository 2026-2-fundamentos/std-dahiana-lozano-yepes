from pathlib import Path
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def main():
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    drivers = pd.read_csv(data_dir / "drivers.csv")
    timesheet = pd.read_csv(data_dir / "timesheet.csv")

    with sqlite3.connect(":memory:") as conn:
        drivers.to_sql("drivers", conn, index=False, if_exists="replace")
        timesheet.to_sql("timesheet", conn, index=False, if_exists="replace")

        query = """
        SELECT
            t.driverId AS driver_id,
            SUM(t."hours-logged") AS hours_logged,
            SUM(t."miles-logged") AS miles_logged,
            d.name AS name
        FROM timesheet AS t
        INNER JOIN drivers AS d
            ON t.driverId = d.driverId
        GROUP BY t.driverId, d.name
        ORDER BY driver_id ASC
        """
        summary = pd.read_sql_query(query, conn)

    summary.to_csv(output_dir / "summary.csv", index=False)

    top10 = summary.sort_values("miles_logged", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10["name"][::-1], top10["miles_logged"][::-1])
    ax.set_xlabel("Miles logged")
    ax.set_title("Top 10 Drivers by Miles Logged")
    fig.tight_layout()
    fig.savefig(output_dir / "top10_drivers.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
