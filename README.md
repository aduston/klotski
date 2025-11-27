# Klotski Puzzle SVG Generator

A Python script to generate laser-ready SVG files for a standard Klotski puzzle.

## Features

-   **Laser Optimized**: Generates files with `0.001in` red cut lines, compatible with Universal Laser Systems and others.
-   **Kerf Compensation**: Automatically adjusts part dimensions to account for the laser beam width.
-   **Clearance Control**: Configurable clearance to ensure pieces slide smoothly in the tray.
-   **Material Optimization**: Nests the large 2x2 piece inside the waste area of the tray rim to save material.
-   **Rounded Corners**: Adds aesthetic rounded corners to all pieces and the tray.

## Usage

Run the script with Python 3:

```bash
python3 klotski.py
```

This will generate two SVG files in the current directory:

1.  **`klotski_thick.svg`** (for 1/4" material):
    -   Contains the 5 rectangular pieces (1x2) and 4 small square pieces (1x1).

2.  **`klotski_thin.svg`** (for 1/8" material):
    -   Contains the Tray Bottom.
    -   Contains the Slotted Tray Rim (bottom layer of the frame).
    -   Contains the Solid Tray Rim (top layer of the frame).
    -   Contains the Large Square Piece (2x2), nested inside the Solid Rim.

## Configuration

You can customize the dimensions and settings by modifying the `generate_klotski_svg` call at the bottom of `klotski.py`:

```python
generate_klotski_svg(
    "klotski",
    unit_size=25,       # Size of one grid unit in mm
    kerf=0.1,           # Laser kerf width in mm
    corner_radius=2,    # Corner radius in mm
    margin=5,           # Margin between parts in mm
    clearance=0.2       # Total clearance gap in mm
)
```

## Fit Verification

The script includes a `check_fit()` function that calculates and prints the theoretical gap between the pieces and the tray to ensure a good fit.

```bash
python3 -c "import klotski; klotski.check_fit()"
```
