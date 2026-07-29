"""
Loads Hugging Face Model
"""

import os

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
        self.tokenizer = None
        self.model = None
        self.generator = None
        self.is_loaded = False

        print("=" * 50)
        print("Loading Hugging Face Model...")
        print("=" * 50)

        # Check if model loading should be skipped (e.g., no internet, offline mode)
        skip_load = os.getenv("SKIP_MODEL_LOAD", "0") == "1"

        if skip_load:
            print("\n[SKIP] Model loading skipped (SKIP_MODEL_LOAD=1).")
            print("[INFO] Running in fallback mode. Responses will be limited.")
            self.is_loaded = False
            return

        # Lazy imports — only import torch/transformers when actually needed
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

            print("[1] Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            token=HF_TOKEN if HF_TOKEN else None,
            )
            print("[✓] Tokenizer loaded")

            print("[2] Loading model...")
            self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            token=HF_TOKEN if HF_TOKEN else None,
            torch_dtype=torch.float32,
            )
            print("[✓] Model loaded")

            print("[3] Creating pipeline...")
            self.generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            )
            print("[✓] Pipeline created")

            self.is_loaded = True
            print("\nModel Loaded Successfully!\n")

        except Exception as e:
            print(f"\n[WARNING] Failed to load model: {e}")
            print("[INFO] Falling back to offline mode. Responses will be limited.")
            self.is_loaded = False

    def generate(self, prompt, max_new_tokens=None, temperature=None, top_p=None, do_sample=None):
        """
        Generate text from a prompt.
        Falls back to None if model is not loaded.
        """
        if not self.is_loaded or self.generator is None:
            return None

        try:
            result = self.generator(
                prompt,
                max_new_tokens=max_new_tokens or MAX_NEW_TOKENS,
                temperature=temperature or TEMPERATURE,
                top_p=top_p or TOP_P,
                do_sample=do_sample if do_sample is not None else DO_SAMPLE,
            )

            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
                # Remove the prompt from the beginning of the generated text
                if generated_text.startswith(prompt):
                    generated_text = generated_text[len(prompt):]
                return generated_text.strip()

            return None

        except Exception as e:
            print(f"[ERROR] Generation failed: {e}")
            return None


# Instantiate the model (will use fallback if loading fails)
healthcare_model = HealthcareModel()
