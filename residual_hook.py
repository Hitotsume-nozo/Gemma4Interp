from loader import Loader
import torch, math
from transformers import AutoModelForMultimodalLM, AutoProcessor


class FwdHook:
    def __init__(self, inst):
        self.inst = inst
        self.handles = []
        self.cache = {}

    def _reset_cache(self):
        self.cache = {
            "x0": None,
            "post_attn": {},
            "post_mlp": {},
            "post_ple": {},
            "res_id": {},
        }

    def _save(self, bucket, idx):
        def fn(module, inputs, output):
            tensor = output[0] if isinstance(output, tuple) else output
            self.cache[bucket][idx] = tensor.detach().cpu()

        return fn

    def _save_x0(self, module, inputs):
        self.cache["x0"] = inputs[0].detach().cpu()

    def attach(self):
        self._reset_cache()
        layers = self.inst.lm.layers
        self.handles.append(layers[0].register_forward_pre_hook(self._save_x0))

        for idx, layer in enumerate(layers):
            self.handles.append(
                layer.post_attention_layernorm.register_forward_hook(
                    self._save("post_attn", idx)
                )
            )
            self.handles.append(
                layer.post_feedforward_layernorm.register_forward_hook(
                    self._save("post_mlp", idx)
                )
            )
            self.handles.append(
                layer.post_per_layer_input_norm.register_forward_hook(
                    self._save("post_ple", idx)
                )
            )
            self.handles.append(layer.register_forward_hook(self._save("res_id", idx)))

    def remove(self):
        for h in self.handles:
            h.remove()
        self.handles.clear()

    def __enter__(self):
        self.attach()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.remove()
