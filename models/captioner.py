from transformers import AutoProcessor, AutoModelForCausalLM
from PIL import Image
import torch
import transformers.dynamic_module_utils as dmu
import spacy

_original_check = dmu.check_imports

def _patched_check(filename):
    try:
        return _original_check(filename)
    except ImportError as e:
        if "flash_attn" in str(e):
            return []  # skip flash_attn requirement
        raise

dmu.check_imports = _patched_check

_nlp = spacy.load("en_core_web_sm")
_STOP_LEMMAS = {
    "small", "large", "clear", "middle", "background", "image",
    "show", "nestle", "surround", "above", "locate", "surround"
}

MODEL_ID = "microsoft/Florence-2-large"

class Captioner:
    def __init__(self, device="cuda:1"):
        self.device = device
        self.processor = AutoProcessor.from_pretrained(MODEL_ID, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            trust_remote_code=True,
            torch_dtype=torch.float16,
            attn_implementation="eager",
        ).to(device)


    def _run_task(self, image: Image.Image, task: str) -> str:
        inputs = self.processor(text=task, images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        if "pixel_values" in inputs:
            inputs["pixel_values"] = inputs["pixel_values"].to(torch.float16)
        output = self.model.generate(
            **inputs, max_new_tokens=256, num_beams=3
        )
        return self.processor.batch_decode(output, skip_special_tokens=True)[0]

    def get_caption(self, image_path: str, location: str = None) -> str:
        image = Image.open(image_path).convert("RGB")
        task = "<DETAILED_CAPTION>"
        caption = self._run_task(image, task)
        if location:
            caption = caption.rstrip(".") + f", located in {location}."
        return caption


    def get_tags(self, image_path: str) -> list[str]:
        image = Image.open(image_path).convert("RGB")
        raw = self._run_task(image, "<OD>")
        tags = [t.strip().lower() for t in raw.split(",") if t.strip()]
        return list(set(tags))
    
    def get_tags_from_caption(self, caption: str) -> list[str]:
        doc = _nlp(caption)
        return list(set(
            token.lemma_.lower() for token in doc
            if token.pos_ in {"NOUN"}          # ADJ removed — too noisy
            and not token.is_stop
            and len(token.text) >= 3
            and token.lemma_.lower() not in _STOP_LEMMAS
        ))

    def unload(self):
        del self.model
