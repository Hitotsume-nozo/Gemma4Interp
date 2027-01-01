import torch
from transformers import AutoModelForMultimodalLM, AutoProcessor


class Loader:
    def __init__(self, model_id="google/gemma-4-E2B"):
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = AutoModelForMultimodalLM.from_pretrained(
            model_id, device_map="auto"
        )
        self.model.eval()

    @property
    def lm(self):
        return self.model.model.language_model

    @property
    def tokenizer(self):
        return self.processor.tokenizer


if __name__ == "__main__":
    inst = Loader()
    print(inst.lm)
