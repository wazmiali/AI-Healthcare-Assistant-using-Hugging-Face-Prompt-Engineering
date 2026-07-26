"""
Loads Hugging Face Model
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

from config import (
    MODEL_NAME,
    HF_TOKEN,
    MAX_NEW_TOKENS,
    TEMPERATURE,
    TOP_P,
    DO_SAMPLE,
)


class HealthcareModel:

    def __init__(self):

        print("=" * 50)
        print("Loading Hugging Face Model...")
        print("=" * 50)

        self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            token=HF_TOKEN if HF_TOKEN else None
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            token=HF_TOKEN if HF_TOKEN else None,
            dtype=torch.float32,      # <-- use dtype instead of torch_dtype
            device_map="auto",
        )

        self.generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
        )

        print("\nModel Loaded Successfully!\n")

    def generate(self, prompt):

        output = self.generator(
            prompt,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=DO_SAMPLE,
            temperature=TEMPERATURE,
            top_p=TOP_P,
            return_full_text=False,   # only return generated text
        )

        return output[0]["generated_text"].strip()


healthcare_model = HealthcareModel()