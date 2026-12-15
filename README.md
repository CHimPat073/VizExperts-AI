# Part Presence Inspection

This project checks whether parts from a CAD-derived stencil mask appear in assembly images. It uses Python, OpenCV, and NumPy to classify each part as present or absent and saves annotated images for review.

## How it works

1. Loads the part names and stencil pixel values from a JSON file.
2. Reads `Mask_00_00.bmp`, where each part is represented by its `StencilValue`, and loads `BG_00.png` as the reference background.
3. For each part, selects the matching mask region and erodes its edges slightly to reduce boundary noise.
4. Checks each test image:
   - If `*TestImage*.png` files exist, compares the pixels inside each part region with `BG_00.png`. A mean color difference below `10` is treated as present.
   - If there are no test images, treats `BG_00.png` itself as the image and checks edge strength around each part boundary. A mean gradient above `17` is treated as present.
5. Writes two annotated copies of each image: present regions are green and absent regions are red, with part labels.

These thresholds are fixed in `main.py` and may need adjustment for different cameras, lighting, or image sets. This is a pixel-level presence check; it does not align images, measure part dimensions, or verify millimeter tolerances.

## Project files

- `main.py` — inspection logic and output generation.
- `0000.json` — part metadata for the root image set, including names and stencil values.
- `Mask_00_00.bmp` — labeled part mask for the root image set.
- `BG_00.png` — reference background for the root image set; also used as the inspected image when no test images are present.
- `*TestImage*.png` — optional test images compared with the reference background.
- `TestCase2/` — a second image set processed with the same logic.
- `architecture.md` — an architecture outline for a more advanced location and size verification system; those measurement features are not implemented by `main.py`.
- `requirements.txt` — Python dependencies.
- `outputs/` — generated annotated images.

## Requirements

- Python 3.9 or newer
- OpenCV (`opencv-python`)
- NumPy

## Setup and run

Run these commands from the project root:

```bash
python -m venv .venv
```

Activate the virtual environment, then install dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

python -m pip install -r requirements.txt
python main.py
```

The script processes the root folder and, if present, `TestCase2/`. Paths are relative to the current working directory, so run `python main.py` from the project root.

## Outputs

Results are written under `outputs/`:

- Root test images: `outputs/<test-image-name>/present_parts.png` and `absent_parts.png`.
- `TestCase2` images: `outputs/TestCase2/<test-image-name>/present_parts.png` and `absent_parts.png`.
- If a folder has no `*TestImage*.png`, its result files are written directly into its output folder.

Each output is a copy of the inspected image with detected present or absent part regions tinted and outlined, and labeled by part name. The console also prints the classification and the score used for each part.
