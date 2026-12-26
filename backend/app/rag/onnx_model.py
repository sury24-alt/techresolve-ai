"""Runs Sentence Transformers models with ONNX Runtime.

The sentence-transformers library needs PyTorch, which alone uses more memory than a free
server has. The authors of these models also publish them as ONNX files with 8-bit numbers.
Those need about a quarter of the space and run without PyTorch.
"""

import numpy as np
import onnxruntime
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

from app.config import settings

MODEL_FILE = "onnx/model_quint8_avx2.onnx"
# Texts are processed in small groups, because memory use grows with the size of a group.
BATCH_SIZE = 8


class OnnxModel:
    def __init__(self, repository: str, max_tokens: int):
        """Load the model. The first time, this downloads about 23 MB."""
        self.tokenizer = Tokenizer.from_file(hf_hub_download(repository, "tokenizer.json"))
        self.tokenizer.enable_truncation(max_tokens)
        self.tokenizer.enable_padding()

        options = onnxruntime.SessionOptions()
        # Give memory back after each run instead of keeping the largest amount ever used.
        options.enable_cpu_mem_arena = False
        options.intra_op_num_threads = settings.model_threads
        self.session = onnxruntime.InferenceSession(
            hf_hub_download(repository, MODEL_FILE), options, providers=["CPUExecutionProvider"]
        )
        self.input_names = {item.name for item in self.session.get_inputs()}

    def run(self, texts: list[str] | list[tuple[str, str]]) -> list[tuple[np.ndarray, np.ndarray]]:
        """Return the model's output and the attention mask for each group of texts.

        The mask is 1 for real tokens and 0 for padding.
        """
        results = []
        for start in range(0, len(texts), BATCH_SIZE):
            encodings = self.tokenizer.encode_batch(texts[start : start + BATCH_SIZE])
            inputs = {
                "input_ids": np.array([item.ids for item in encodings], dtype=np.int64),
                "attention_mask": np.array(
                    [item.attention_mask for item in encodings], dtype=np.int64
                ),
                "token_type_ids": np.array([item.type_ids for item in encodings], dtype=np.int64),
            }
            used = {name: value for name, value in inputs.items() if name in self.input_names}
            results.append((self.session.run(None, used)[0], inputs["attention_mask"]))
        return results
