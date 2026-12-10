from pathlib import Path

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

    summary = (
        timesheet.groupby("driverId", as_index=False)[["hours-logged", "miles-logged"]]
        .sum()
        .merge(drivers[["driverId", "name"]], on="driverId")
        .sort_values("driverId")
        .reset_index(drop=True)
    )
    summary.to_csv(output_dir / "summary.csv", index=False)

    top10 = summary.sort_values("miles-logged", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10["name"][::-1], top10["miles-logged"][::-1])
    ax.set_xlabel("Miles logged")
    ax.set_title("Top 10 Drivers by Miles Logged")
    fig.tight_layout()
    fig.savefig(output_dir / "top10_drivers.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
