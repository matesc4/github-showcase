"""Ein einzelnes JPEG oder PNG lokal für die Weitergabe vorbereiten."""

import argparse
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError


MAX_BYTES = 16 * 1024 * 1024
MAX_PIXELS = 24_000_000
MAX_EDGE = 4096


def decode(source: Path, *, lang: str = "de") -> Image.Image:
    if not source.is_file():
        raise ValueError("Die Eingabe muss eine vorhandene Datei sein." if lang == "de"
                         else "Choose an existing input file.")
    with source.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Die Eingabe ist größer als 16 MiB." if lang == "de"
                         else "The input exceeds 16 MiB.")

    with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as image:
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Das Bild überschreitet 24 Millionen Pixel." if lang == "de"
                             else "The image exceeds 24 million pixels.")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Nur Einzelbilder sind zulässig." if lang == "de"
                             else "Only single-frame images are supported.")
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
            cover: tuple[int, int, int, int] | None = None,
            *, lang: str = "de") -> tuple[int, int]:
    """Das Rechteck bezieht sich auf das aufrecht angezeigte Bild in Originalgröße."""
    if target.suffix.lower() not in {".jpg", ".jpeg"}:
        raise ValueError("Das Ziel braucht die Endung .jpg oder .jpeg." if lang == "de"
                         else "Use .jpg or .jpeg for the output.")
    if not 1 <= edge <= MAX_EDGE:
        raise ValueError(f"Die Kantenlänge muss zwischen 1 und {MAX_EDGE} liegen." if lang == "de"
                         else f"The longest edge must be between 1 and {MAX_EDGE}.")
    image = decode(source, lang=lang)
    if cover is not None:
        x, y, width, height = cover
        if (min(x, y) < 0 or min(width, height) <= 0
                or x + width > image.width or y + height > image.height):
            raise ValueError(f"Das Rechteck muss vollständig in {image.width} × "
                             f"{image.height} Pixeln liegen und eine positive Größe haben."
                             if lang == "de" else
                             f"The rectangle must have positive dimensions and fit "
                             f"inside {image.width} × {image.height} pixels.")
        # Vor dem Verkleinern ersetzen, damit kein verdecktes Detail einfließt.
        image.paste((0, 0, 0), (x, y, x + width, y + height))
    image.thumbnail((edge, edge), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "JPEG", quality=92, subsampling=0)
    with target.open("xb") as stream:
        stream.write(buffer.getbuffer())
    return image.size


class PhotoParser(argparse.ArgumentParser):
    """Keep usage and validation messages in the requested language."""

    def __init__(self, lang):
        self.de = lang == "de"
        super().__init__(prog="photo.py", add_help=False, allow_abbrev=False,
                         description=__doc__ if self.de else
                         "Prepare one local JPEG or PNG for sharing.")
        self._positionals.title = "Dateien" if self.de else "Files"
        self._optionals.title = "Optionen" if self.de else "Options"

    def format_help(self):
        help_text = super().format_help()
        return help_text.replace("usage: ", "Aufruf: ", 1) if self.de else help_text

    def error(self, message):
        # Built-in syntax diagnostics vary by Python version and locale.
        if self.de:
            message = "Ungültiger Aufruf. Mit --lang de --help die Argumente prüfen."
        self.fail(message)

    def fail(self, message):
        label = "Fehler" if self.de else "Error"
        self.exit(2, f"{label} · {message}\\n")


def main(argv=None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Choose the help language before argparse handles --help.
    language = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    language.add_argument("--lang", choices=("en", "de"), default="de")
    lang = language.parse_known_args(argv)[0].lang
    de = lang == "de"
    parser = PhotoParser(lang)
    parser.add_argument("-h", "--help", action="help",
                        help="Hilfe anzeigen" if de else "Show this help")
    parser.add_argument("--lang", choices=("en", "de"), default=lang,
                        help="Sprache (Standard de)" if de else "Language (default de)")
    parser.add_argument("source", type=Path, metavar="EINGABE" if de else "INPUT",
                        help="Lokale JPEG- oder PNG-Datei" if de else "Local JPEG or PNG")
    parser.add_argument("target", type=Path, metavar="AUSGABE" if de else "OUTPUT",
                        help="Neue JPEG-Datei" if de else "New JPEG file")
    parser.add_argument("--edge", "--kante", type=int, default=1600, metavar="PX",
                        help="Längste Seite (Standard 1600)" if de else "Longest edge (default 1600)")
    parser.add_argument("--cover", "--abdecken", type=int, nargs=4,
                        metavar=("X", "Y", "BREITE", "HÖHE") if de else ("X", "Y", "WIDTH", "HEIGHT"),
                        help="Schwarzes Rechteck nach Ausrichtung, vor Verkleinerung" if de
                        else "Black rectangle after orientation, before resizing")
    args = parser.parse_args(argv)
    try:
        width, height = prepare(args.source, args.target, args.edge, args.cover, lang=lang)
    except FileExistsError:
        parser.fail("Die Zieldatei existiert bereits. Bitte einen neuen Namen wählen."
                    if de else "Output already exists. Choose a new name.")
    except (UnidentifiedImageError, Image.DecompressionBombError, SyntaxError):
        parser.fail("Kein lesbares JPEG oder PNG innerhalb der Bildgrenzen."
                    if de else "Expected a readable JPEG or PNG within the limits.")
    except ValueError as exc:
        parser.fail(str(exc))
    except OSError:
        parser.fail("Lesen oder Schreiben fehlgeschlagen. Bilddaten, Ordner und Rechte prüfen."
                    if de else "Read or write failed. Check image data, folders and permissions.")
    print(f"JPEG gespeichert ({width} × {height} Pixel)." if de
          else f"JPEG saved ({width} × {height} pixels).")


if __name__ == "__main__":
    main()
