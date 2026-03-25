import os
import warnings
warnings.filterwarnings("ignore", category=FutureWarning, module="huggingface_hub")

import argparse
from pathlib import Path
from models.captioner import Captioner
from models.geolocator import Geolocator
from utils.tag_cleaner import clean_tags, expand_tags
from exporters.iptc import write_iptc
from exporters.csv import append_row
from utils.category_picker import pick_categories



IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tiff"}

def get_images(path: str) -> list[str]:
    p = Path(path)
    if p.is_file():
        return [str(p)]
    return [str(f) for f in p.iterdir() if f.suffix.lower() in IMAGE_EXTS]

def location_to_tags(location_str: str) -> list[str]:
    """Split 'El Nido, Palawan, Philippines' into individual tags."""
    return [p.strip() for p in location_str.split(",") if p.strip()]

def process(image_path: str, captioner, geolocator, location_hint: str | None, csv_path: str):
    print(f"\nProcessing: {image_path}")

    caption = captioner.get_caption(image_path, location = location_hint)
    raw_tags = captioner.get_tags(image_path) + captioner.get_tags_from_caption(caption)
    print(f"  Caption: {caption}")
    

    place_tags = []
    if location_hint:
        place_tags = location_to_tags(location_hint)
        print(f"  Location (from hint): {place_tags}")
    else:
        geo = geolocator.predict(image_path)
        if geo:
            place_tags = [geo["city"], geo["region"], geo["country"]]
            place_tags = [t for t in place_tags if t]
            print(f"  Location (GeoCLIP, score={geo['score']:.2f}): {place_tags}")

    expanded_tags = expand_tags(raw_tags)
    keywords = clean_tags(expanded_tags, extra=place_tags)
    print(f"  Tags ({len(keywords)}): {keywords}")

    categories = pick_categories(caption, keywords)  
    print(f" Categories: {categories}")
    
    write_iptc(image_path, caption, keywords)
    append_row(csv_path, image_path, caption, keywords, categories)

def main():
    parser = argparse.ArgumentParser(description="Stock photo tagger")
    parser.add_argument("input", help="Image file or folder")
    parser.add_argument("--location", "-l", help='Location hint e.g. "El Nido, Palawan"', default=None)
    parser.add_argument("--csv", default="output/submission.csv", help="Output CSV path")
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()

    os.makedirs("output", exist_ok=True)
    images = get_images(args.input)
    print(f"Found {len(images)} image(s)")

    captioner = Captioner(device=args.device)
    geolocator = Geolocator(device="cpu")  # GeoCLIP fine on CPU

    for img in images:
        process(img, captioner, geolocator, args.location, args.csv)

    captioner.unload()
    print(f"\nDone. CSV saved to {args.csv}")

if __name__ == "__main__":
    main()
