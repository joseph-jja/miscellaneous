import os
import sys
import ollama

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "qwen2.5:1.5b")
MEDICAL_MODEL = os.getenv("MEDICAL_MODEL", "medgemma:4b")
FISH_MODEL = os.getenv("FISH_MODEL", "qwen2.5:7b")

CLASSIFIER_PROMPT = """Classify the user's message into one of two categories:
- MEDICAL: human medicine, diseases, symptoms, pharmacology, anatomy, clinical terms.
- FISH: aquariums, fish species, water chemistry (pH, ammonia, nitrite, nitrate), aquatic care.

Reply with ONLY the single word MEDICAL or FISH. Nothing else."""

MEDICAL_SYSTEM_PROMPT = (
    "You are a concise medical reference assistant. Provide accurate, structured "
    "explanations using clear clinical terminology and bullet points."
)

FISH_SYSTEM_PROMPT = (
    "You are an aquatic biology and aquarium water chemistry specialist. Provide "
    "precise calculations, safe parameter ranges, and practical care steps."
)

client = ollama.Client(host=OLLAMA_HOST)


def classify_prompt(user_prompt: str) -> str:
    response = client.chat(
        model=ROUTER_MODEL,
        messages=[
            {"role": "system", "content": CLASSIFIER_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={
            "temperature": 0.0,
            "num_predict": 5,
        },
    )
    decision = response.message.content.strip().upper()
    return "MEDICAL" if "MEDICAL" in decision else "FISH"


def ask_router(user_prompt: str, image_paths: list[str] | None = None) -> None:
    category = classify_prompt(user_prompt)

    if category == "MEDICAL":
        target_model = MEDICAL_MODEL
        system_prompt = MEDICAL_SYSTEM_PROMPT
    else:
        target_model = FISH_MODEL
        system_prompt = FISH_SYSTEM_PROMPT

    print(f"\n[Routed to {category} -> {target_model}]\n")

    user_message: dict = {"role": "user", "content": user_prompt}
    if image_paths and category == "MEDICAL":
        # MedGemma 4B natively supports local image file paths in the Ollama SDK
        user_message["images"] = image_paths

    stream = client.chat(
        model=target_model,
        messages=[
            {"role": "system", "content": system_prompt},
            user_message,
        ],
        options={
            "temperature": 0.2,  # Lower temperature reduces clinical hallucination
        },
        stream=True,
    )
    for chunk in stream:
        print(chunk.message.content, end="", flush=True)
    print("\n")


if __name__ == "__main__":
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Explain the mechanism of action of beta-blockers."
    ask_router(prompt)