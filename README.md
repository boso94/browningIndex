# PizzaColor

A Python application for analyzing pizza color. You can compare against a reference color or just analyse an image. The project uses image processing and LAB color space analysis.

## Features

- **Calibration**: Set a reference color from a known object in an image
- **Single Image Analysis**: Analyze one pizza image and generate heatmaps (comparison results are only valid if a reference color was set)
- **Batch Analysis**: Process multiple images in a folder
- **Heatmap Visualization**: Visualize color differences (ΔE and ΔL) as composite images
- **Statistical Metrics**: Calculate mean, standard deviation, entropy and mean Browning Index for color differences

## Installation

### Requirements

- Python 3.x

### Setup

```bash
# Clone the repository
cd pizzaColor

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On macOS/Linux

# TKinter is required. Install it on Ubuntu systems with
sudo apt install python3-tk

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Running the Application

```bash
python gui.py
```

### Workflow

The GUI provides three main actions:

1. **Calibration**: Select an image and choose a region of interest (ROI) to define the target/reference color
2. **Single Image Analysis**: Select a pizza image, adjust the detected circle ROI, and generate analysis
3. **Batch Analysis**: Select a folder containing pizza images to process all images at once

### Output

Analysis results are saved to the `output/` directory:
- `{image_name}_stats.csv`: Statistical metrics (mean L, a, b, ΔL, ΔE, entropy, Browning Index)
- `{image_name}_heatmap_composite.png`: Side-by-side heatmaps showing ΔE and ΔL

## How It Works

### Color Space

The application converts RGB images to LAB color space for perceptually accurate color comparison:
- **L**: Lightness (luminance)
- **a**: Green-red component
- **b**: Blue-yellow component

### Circle Detection

Pizza boundaries are detected using Hough Circle Transform on grayscale images.

### Metrics Explained

| Metric | Description | Goal |
|--------|-------------|------|
| **ΔL (Delta L)** | Difference in lightness between pizza and reference | Mean → 0 |
| **ΔE (Delta E)** | Total color distance in LAB space | Minimize |
| **Entropy (ΔL)** | Uniformity of lightness across pizza | Minimize |
| **Browning Index (BI)** | Maillard reaction browning measure | Match target |


## Project Structure

```
pizzaColor/
├── analysis.py      # Core image analysis (heatmaps, statistics)
├── calibration.py   # Reference color calibration
├── gui.py           # Tkinter GUI application
├── utils.py         # Helper functions (ΔE, ΔL calculations)
├── requirements.txt # Python dependencies
├── output/         # Generated analysis results
└── colore_riferimento.json  # Reference color (generated)
```

## Dependencies

- opencv-python
- numpy
- scikit-image
- matplotlib
- pandas
- scipy
- PyQt6
- TKinter

See `requirements.txt` for complete list.

## License

MIT
