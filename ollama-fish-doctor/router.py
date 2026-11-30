import os
import sys
import ollama

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
FISH_MODEL = os.getenv("FISH_MODEL", "qwen2.5:7b")
FISH_MED_MODEL = os.getenv("FISH_MED_MODEL", "medgemma:4b")

CLASSIFIER_PROMPT = """You are a router for an aquarium and fish-keeping assistant.
Classify the user's message into one of two categories:
- FISH_MED: fish diseases, parasites (ich, velvet, flukes), infections (fin rot, dropsy), injuries, symptoms, and aquatic veterinary treatments or medications.
- FISH_CARE: water chemistry (pH, ammonia, nitrite, nitrate, GH/KH, salinity), cycling, filtration, species compatibility, feeding, and tank setup.

Reply with ONLY the single label FISH_MED or FISH_CARE. Nothing else."""

FISH_SYSTEM_PROMPT = (
    "You are an expert aquarist, aquatic biologist, and fish health specialist. "
    "Answer strictly within the context of fish, aquatic invertebrates, and aquarium systems. "
    "Provide safe water parameter ranges, accurate dosing calculations, and practical diagnostic or care steps."
)

client = ollama.Client(host=OLLAMA_HOST)


def classify_prompt(user_prompt: str) -> str:
    response = client.chat(
        model=FISH_MODEL,
        messages=[
            {"role": "system", "content": CLASSIFIER_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={
            "temperature": 0.0,
            "num_predict": 6,
        },
    )
    decision = response.message.content.strip().upper()
    return "FISH_MED" if "FISH_MED" in decision else "FISH_CARE"


def ask_router(user_prompt: str, image_paths: list[str] | None = None) -> None:
    category = classify_prompt(user_prompt)
    target_model = FISH_MED_MODEL if category == "FISH_MED" else FISH_MODEL

    print(f"\n[Routed to {category} -> {target_model}]\n")

    user_message: dict = {"role": "user", "content": user_prompt}
    if image_paths and category == "FISH_MED":
        # MedGemma 4B supports inspecting photos of sick fish or lesions
        user_message["images"] = image_paths

    stream = client.chat(
        model=target_model,
        messages=[
            {"role": "system", "content": FISH_SYSTEM_PROMPT},
            user_message,
        ],
        options={
            "temperature": 0.2,
        },
        stream=True,
    )
    for chunk in stream:
        print(chunk.message.content, end="", flush=True)
    print("\n")


if __name__ == "__main__":
    prompt = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "My betta has white cottony patches on its fins. How do I treat it?"
    )
    ask_router(prompt)
