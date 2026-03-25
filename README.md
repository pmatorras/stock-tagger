# stock-tagger

Automatically generate captions, keywords, and IPTC metadata for stock photos using local AI models (Florence-2 + GeoCLIP).

## Requirements

- Python 3.10+
- CUDA-capable GPU recommended (CPU works but is slow)
- [ExifTool](https://exiftool.org) — system dependency for writing IPTC metadata
  - **Windows**: download the executable, rename to `exiftool.exe`, add to PATH
  - **Linux**: `sudo apt install libimage-exiftool-perl`

## Installation

### System Dependencies
This project requires **ExifTool** to write IPTC metadata to images.

- **Windows**: Download the [Windows Executable](https://exiftool.org), rename `exiftool(-k).exe` to `exiftool.exe`, and add its folder to your **System PATH**.
- **Linux**: `sudo apt install libimage-exiftool-perl`
- **macOS**: `brew install exiftool`

### Python Setup

```bash
git clone https://github.com/pmatorras/stock-tagger
cd stock-tagger
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux:
source .venv/bin/activate

# Install dependencies
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

> **Note**: `flash_attn` is NOT required. The code uses `attn_implementation="eager"` explicitly.

## Usage

```bash
# Single image
python tagger.py photos/image.jpg --location "El Nido, Palawan, Philippines"

# Whole folder
python tagger.py photos/ --location "Valles Pasiegos, Cantabria, Spain"

# Without location hint (GeoCLIP predicts from image)
python tagger.py photos/

# CPU only
python tagger.py photos/ --device cpu
```


## Output

- `output/submission.csv` — filename, description, keywords, category
- IPTC metadata written directly into each image (requires exiftool)


## Models

Downloaded automatically on first run (~1GB total):

- [microsoft/Florence-2-large](https://huggingface.co/microsoft/Florence-2-large) — captioning and object detection
- [GeoCLIP](https://github.com/VicenteVivan/geo-clip) — GPS prediction from image content