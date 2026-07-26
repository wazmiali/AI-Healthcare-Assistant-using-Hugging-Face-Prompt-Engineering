from transformers import pipeline

pipe = pipeline(
    "text-generation",
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0"
)

result = pipe(
    "What is diabetes?",
    max_new_tokens=100
)

print(result)