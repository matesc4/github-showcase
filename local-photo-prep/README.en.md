[Deutsch](README.md) · **English** · [All examples](../README.md)

# Local photo preparation

A fictional test device carries a visible ID. The Python tool rotates the image according to its EXIF orientation, optionally covers a rectangle and limits the longest edge. It creates a new JPEG and leaves the input untouched.

| Input · 960 × 600 px | Output · 720 × 450 px |
| --- | --- |
| ![Test device with a fictional ID](examples/eingabe.png) | ![Smaller JPEG with the ID covered](examples/ausgabe.jpg) |

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline.

The slider compares two prepared files at the same display width. To make the output yourself, run the commands below from the folder containing [photo.py](photo.py). The only dependency is [Pillow](requirements.txt). Installation needs access to the package. Processing runs locally.

## Before installing

The browser comparison needs no Python installation. If you run the Python tool, use the included examples or other trusted test images only.

[Pillow 13.0.0 is affected by CVE-2026-137940](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9). The tool opens only JPEG and PNG and does not use the affected `ImageMath` operations. The library itself remains affected. [Release status and tests](../SECURITY.md#known-dependency-advisory)

## Windows · PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe photo.py examples/eingabe.png demo.jpg --lang en --edge 720 --cover 573 375 234 52
.\.venv\Scripts\python.exe -B -m unittest -v
```

## Linux and macOS

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python photo.py examples/eingabe.png demo.jpg --lang en --edge 720 --cover 573 375 234 52
.venv/bin/python -B -m unittest -v
```

Expect a 720 × 450 JPEG with a black rectangle over the ID. Choose a new filename on each run. Its parent folder must exist. Use `--lang en --help` for English help. German is the default for compatibility. `--kante` and `--abdecken` are aliases for `--edge` and `--cover` in either language.

## Verify the mask

`--cover X Y WIDTH HEIGHT` refers to the upright image **before resizing**. Measure from the top left (0, 0), moving right and down. This example replaces columns 573–806 and rows 375–426 inclusive. The whole rectangle must fit. Omitting the option leaves the ID visible.

Resizing blends neighbouring pixels. Replacing the pixels first prevents the covered colours from influencing the output. One of the [tests](test_photo.py) creates two images that differ only inside the rectangle. Both must produce identical JPEG bytes. Other tests cover orientation, metadata, size limits, overwrite protection and the two command languages.

## Limits

- One still JPEG or PNG of at most 16 MiB and 24 million pixels. `--edge` accepts 1–4096 pixels and defaults to 1600. Small inputs are never enlarged.
- Only pixels are pasted onto a fresh RGB surface. Input EXIF (including GPS), comments and embedded colour profiles are omitted. The encoder can add its own format information.
- Transparent areas are flattened against white. JPEG compression and the absence of colour management may change details and colours.
- **Review the entire output before sharing.** Allow a margin around the ID, check reflections and check the filename. The tool does not detect sensitive content automatically or guarantee anonymity.

## Test the interaction

With Node.js 20 or later, run `node --test test.mjs` to exercise the embedded script against a lightweight model of the page. The test covers both languages offline.

The [pixel test diagram](index.html?lang=en) shows two white images differing only in a red or blue rectangle. The test verifies that the PNG inputs differ and compares every byte of the two JPEGs (43 × 26 pixels) after covering and resizing.
