"""Ein einzelnes JPEG oder PNG lokal für die Weitergabe vorbereiten."""

import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError


MAX_BYTES = 16 * 1024 * 1024
MAX_PIXELS = 24_000_000
MAX_EDGE = 4096


def decode(source: Path) -> Image.Image:
    if not source.is_file():
        raise ValueError("Die Eingabe muss eine vorhandene Datei sein.")
    with source.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Die Eingabe ist größer als 16 MiB.")

    with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as image:
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Das Bild überschreitet 24 Millionen Pixel.")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Nur Einzelbilder sind zulässig.")
        ImageOps.exif_transpose(image, in_place=True)
        # Auf einem frischen, weißen Hintergrund ausschließlich Pixel übernehmen.
        rgb = Image.new("RGB", image.size, "white")
        if "A" in image.getbands() or "transparency" in image.info:
            rgba = image.convert("RGBA")
            rgb.paste(rgba, mask=rgba.getchannel("A"))
        else:
            rgb.paste(image)
        return rgb


def prepare(source: Path, target: Path, edge: int = 1600,
            cover: tuple[int, int, int, int] | None = None) -> tuple[int, int]:
    """Das Rechteck bezieht sich auf das aufrecht angezeigte Bild in Originalgröße."""
    if target.suffix.lower() not in {".jpg", ".jpeg"}:
        raise ValueError("Das Ziel braucht die Endung .jpg oder .jpeg.")
    if not 1 <= edge <= MAX_EDGE:
        raise ValueError(f"Die Kantenlänge muss zwischen 1 und {MAX_EDGE} liegen.")
    image = decode(source)
    if cover is not None:
        x, y, width, height = cover
        if (min(x, y) < 0 or min(width, height) <= 0
                or x + width > image.width or y + height > image.height):
            raise ValueError(f"Das Rechteck muss vollständig in {image.width} × "
                             f"{image.height} Pixeln liegen und eine positive Größe haben.")
        # Vor dem Verkleinern ersetzen, damit kein verdecktes Detail einfließt.
        image.paste((0, 0, 0), (x, y, x + width, y + height))
    image.thumbnail((edge, edge), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "JPEG", quality=92, subsampling=0)
    with target.open("xb") as stream:
        stream.write(buffer.getbuffer())
    return image.size


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eingabe", type=Path, help="eine lokale JPEG- oder PNG-Datei")
    parser.add_argument("ausgabe", type=Path, help="neue JPEG-Datei")
    parser.add_argument("--kante", type=int, default=1600, help="längste Seite in Pixeln (Standard 1600)")
    parser.add_argument("--abdecken", type=int, nargs=4, metavar=("X", "Y", "BREITE", "HÖHE"),
                        help="schwarzes Rechteck nach Ausrichtung, vor Verkleinerung")
    args = parser.parse_args()
    try:
        width, height = prepare(args.eingabe, args.ausgabe, args.kante, args.abdecken)
    except FileExistsError:
        parser.error("Die Zieldatei existiert bereits. Bitte einen neuen Namen wählen.")
    except (UnidentifiedImageError, Image.DecompressionBombError, SyntaxError):
        parser.error("Kein lesbares JPEG oder PNG innerhalb der Bildgrenzen.")
    except ValueError as exc:
        parser.error(str(exc))
    except OSError:
        parser.error("Lesen oder Schreiben fehlgeschlagen. Bilddaten, Ordner und Rechte prüfen.")
    print(f"JPEG gespeichert ({width} × {height} Pixel).")


if __name__ == "__main__":
    main()
