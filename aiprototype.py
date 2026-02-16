import os
import io
from pathlib import Path
from datetime import datetime

from google import genai
from google.genai import types
from PIL import Image

API_KEY = os.environ.get("GOOGLE_API_KEY", "AIzaSyBYpDRWsFZ5z_f1kT_89b3CFVUenBaw8H0")
OUTPUT_DIR = Path("generated_images")
IMAGE_GEN_MODEL = "imagen-4.0-generate-001"

client = None

def get_client():
    global client
    if API_KEY == "YOUR_API_KEY_HERE":
        raise ValueError("Set GOOGLE_API_KEY environment variable or edit API_KEY in this script.")
    if client is None:
        client = genai.Client(api_key=API_KEY)
    return client


def generate_image(prompt, number_of_images=1, aspect_ratio="9:16", output_dir=OUTPUT_DIR):
    client = get_client()
    output_dir.mkdir(parents=True, exist_ok=True)

    response = client.models.generate_images(
        model=IMAGE_GEN_MODEL,
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=number_of_images,
            aspect_ratio=aspect_ratio,
            safety_filter_level="block_low_and_above",
        ),
    )

    saved_paths = []
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    for idx, generated_image in enumerate(response.generated_images):
        image = Image.open(io.BytesIO(generated_image.image.image_bytes))
        safe_prompt = "".join(c if c.isalnum() or c in " _-" else "" for c in prompt)
        filename = f"{timestamp}_{safe_prompt[:40].strip().replace(' ', '_')}_{idx + 1}.png"
        filepath = output_dir / filename
        image.save(filepath, format="PNG")
        saved_paths.append(filepath)

    return saved_paths


def generate_variations(prompts, aspect_ratio="1:1"):
    return {prompt: generate_image(prompt, number_of_images=1, aspect_ratio=aspect_ratio) for prompt in prompts}


def main():
    generate_image(
        prompt="A majestic snow-capped mountain at golden hour, photorealistic, 8K",
        number_of_images=1,
    )

    generate_image(
        prompt="A cozy Japanese tea house surrounded by cherry blossoms, watercolor style",
        number_of_images=2,
    )

    generate_variations(
        prompts=[
            "Futuristic city skyline at night with neon lights, cyberpunk aesthetic",
            "A serene forest path covered in autumn leaves, soft morning light",
        ],
    )


if __name__ == "__main__":
    main()