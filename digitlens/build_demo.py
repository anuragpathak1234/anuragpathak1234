"""Bundle the model data, styles and scripts as a single offline HTML file."""
import json
from pathlib import Path

from digitlens import K, load_split
from evaluate import experiment

ROOT = Path(__file__).parent
WEB = ROOT / "web"
ALPHABET = "0123456789abcdefg"


def pack(image, digit):
    return str(digit) + "".join(ALPHABET[pixel] for pixel in image.flat)


def build(report):
    images, labels, train, test = load_split()
    data = {
        "k": K,
        "train": [pack(images[i], labels[i]) for i in train],
        "test": [pack(images[i], labels[i]) for i in test],
        "runs": {
            key: {
                "correct": result["correct"],
                "errors": [m["test_index"] for m in result["mistakes"]],
            }
            for key, result in report["runs"].items()
        },
    }
    page = (WEB / "page.html").read_text(encoding="utf-8")
    for marker, source in [("STYLE", "style.css"), ("MODEL", "knn.js"), ("APP", "app.js")]:
        page = page.replace(f"/* {marker} */", (WEB / source).read_text(encoding="utf-8"))
    return page.replace("__DATA__", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    (ROOT / "DigitLens.html").write_text(build(experiment()), encoding="utf-8")
    print("Open DigitLens.html in your browser.")
