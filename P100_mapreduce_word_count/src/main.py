import shutil
import string
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
INPUT_DIR = ACTIVITY_DIR / "temp" / "input"
OUTPUT_DIR = ACTIVITY_DIR / "temp" / "output"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def _mapper(files: list[Path], copies: int = 1000) -> list[tuple[str, int]]:
    pairs = []
    translator = str.maketrans("", "", string.punctuation)
    for file_path in files:
        text = file_path.read_text(encoding="utf-8").lower().translate(translator)
        for word in text.split():
            pairs.append((word, copies))
    return pairs


def _reducer(pairs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    result = []
    for key, value in sorted(pairs):
        if result and result[-1][0] == key:
            result[-1] = (key, result[-1][1] + value)
        else:
            result.append((key, value))
    return result


def main():
    for folder in (INPUT_DIR, OUTPUT_DIR, SUBMISSION_DIR):
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True, exist_ok=True)

    data_files = sorted(DATA_DIR.glob("*.txt"))
    pairs = _mapper(data_files, copies=1000)
    reduced = _reducer(pairs)

    for target_dir in (OUTPUT_DIR, SUBMISSION_DIR):
        lines = [f"{word}\t{count}" for word, count in reduced]
        (target_dir / "part-00000").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (target_dir / "_SUCCESS").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
