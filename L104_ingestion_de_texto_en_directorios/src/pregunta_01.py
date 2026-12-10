from pathlib import Path
import zipfile
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def pregunta_01():
  if not (DATA_DIR / "train").exists():
    for archivo_zip in DATA_DIR.glob("*.zip"):
      with zipfile.ZipFile(archivo_zip, "r") as z:
        z.extractall(DATA_DIR)

  SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

  for split in ("train", "test"):
    split_dir = DATA_DIR / split
    registros = []

    for carpeta_sentimiento in sorted(split_dir.iterdir()):
      if not carpeta_sentimiento.is_dir():
        continue
      target = carpeta_sentimiento.name

      for archivo_txt in sorted(carpeta_sentimiento.glob("*.txt")):
        phrase = archivo_txt.read_text(encoding="utf-8").strip()
        registros.append({"phrase": phrase, "target": target})

    df = pd.DataFrame(registros, columns=["phrase", "target"])
    df.to_csv(SUBMISSION_DIR / f"{split}_dataset.csv", index=False)