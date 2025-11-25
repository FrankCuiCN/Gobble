import os
import base64
from pathlib import Path
from openai import OpenAI


def get_meta_data(path):
    p = Path(path)
    original_file_name = p.parent.name
    idx_page, part = p.stem.split('_')
    return [original_file_name, int(idx_page), part]


def process_image(image_path, prompt):
    original_file_name, idx_page, part_of_the_page = get_meta_data(image_path)
    print("Original File Name:", original_file_name)
    print("Idx Page:", idx_page)
    print("Part of the Page:", part_of_the_page)

    # Create the folder for all responses
    target_folder = os.path.join("./all_responses", original_file_name)
    os.makedirs(target_folder, exist_ok=True)

    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode("utf-8")

    # Create client
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    # Create messages
    messages = [{
        "role": "user",
        "content": [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}},
                    {"type": "text", "text": prompt}],
    }]

    # Get response
    response = client.chat.completions.create(
        model="openai/gpt-5-nano",  # "anthropic/claude-sonnet-4.5",
        messages=messages,
        max_tokens=4096,
        temperature=1.0,
        reasoning_effort="low",  # "high"
    )
    response = response.choices[0].message.content

    # Save `response`
    with open(os.path.join(target_folder, f"{idx_page}_{part_of_the_page}.txt"), "w", encoding="utf-8") as f:
        f.write(response)


if __name__ == "__main__":
    out = process_image("./all_images/my_pdf.pdf/0_a.png", "What is in this image?")
    print(out)
