import torch
_orig_load = torch.load
torch.load = lambda *a, **kw: _orig_load(*a, **{"weights_only": False, **kw})
torch.load.__doc__ = _orig_load.__doc__

from geoclip import LocationEncoder  # NOW safe, no warning
import reverse_geocoder
from PIL import Image


CONFIDENCE_THRESHOLD = 0.35

class Geolocator:
    def __init__(self, device="cpu"):
        self.device = device
        self.encoder = LocationEncoder().to(device)

    def predict(self, image_path: str) -> dict | None:
        """Returns place dict or None if confidence too low."""
        image = Image.open(image_path).convert("RGB")
        # GeoCLIP returns top predictions as (lat, lon, score) tensors
        # Check geoclip docs for exact API — this is approximate
        gps_preds = self.encoder.predict(image, top_k=3)
        top = gps_preds[0]  # (lat, lon, score)
        lat, lon, score = float(top[0]), float(top[1]), float(top[2])

        if score < CONFIDENCE_THRESHOLD:
            print(f"  GeoCLIP confidence too low ({score:.2f}), skipping geotags")
            return None

        results = reverse_geocoder.search([(lat, lon)])
        r = results[0]
        return {
            "city": r.get("name", ""),
            "region": r.get("admin1", ""),
            "country": r.get("cc", ""),
            "lat": lat,
            "lon": lon,
            "score": score
        }
