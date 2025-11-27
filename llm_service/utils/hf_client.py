from huggingface_hub import InferenceClient
import os
from dotenv import load_dotenv
from typing import List

load_dotenv()

class LLMClient:
    """Wrapper around HuggingFace InferenceClient with model switching"""

    MODELS = {
        "mistral": "mistralai/Mistral-7B-Instruct-v0.2",
        "zephyr":  "HuggingFaceH4/zephyr-7b-beta",
        "llama":   "meta-llama/Llama-3.2-3B-Instruct"
    }

    def __init__(self):
        self.token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
        if not self.token:
            raise ValueError("HUGGINGFACEHUB_API_TOKEN not found in .env")
        
        self.client = InferenceClient(token=self.token)
        self.current_model = "llama"  # default
        print(f"LLMClient initialized with {self.current_model}")

    def switch_model(self, name: str) -> str:
        if name in self.MODELS:
            self.current_model = name
            return f"Switched to {name}"
        return "Model not found"

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        try:
            print(f"Generating with {self.current_model}...")
            resp = self.client.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model=self.MODELS[self.current_model],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            return f"LLM Error: {str(e)}"

    def available_models(self) -> List[str]:
        return list(self.MODELS.keys())

    def current(self) -> str:
        return self.current_model