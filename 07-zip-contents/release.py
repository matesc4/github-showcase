"""Build and check a temporary release of the standalone ZIP demo."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent


def build(path):
    # The independent reference list is only used after the archive closes.
    with ZipFile(path, "x", compression=ZIP_DEFLATED) as archive:
        for source in [HERE / "index.html", *sorted(HERE.glob("preview*.svg")), HERE.parent / "LICENSE"]:
            archive.write(source, source.name)


def verify(path):
    expected = json.loads((HERE / "release-manifest.json").read_text(encoding="utf-8"))
    with ZipFile(path) as archive:
        names = Counter(archive.namelist())
        if names != Counter(expected.keys()):
            raise ValueError("Unexpected, missing or repeated ZIP entry")
        for name, source in expected.items():
            # read() verifies the CRC. Compare the decompressed bytes as well.
            if archive.read(name) != (HERE.parent / source).read_bytes():
                raise ValueError(f"Content mismatch: {name}")
        return sorted(names)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        path = Path(folder) / "zip-demo.zip"
        build(path)
        print("Verified / Geprüft", ", ".join(verify(path)))
