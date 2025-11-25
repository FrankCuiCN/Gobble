import os
import tqdm
import shutil
from PIL import Image
from process_pdf import process_pdf
from process_image import process_image

import threading
from concurrent.futures import ThreadPoolExecutor, as_completed


PROMPT = """
Does this image include information about the hyperparameter choice? Specifically, the learning rate they use?
Response format: Single captalized English word: `YES` or `NO`
""".strip()


# ----- #
# Stage 1: Transport all information from `paper_pool` to `all_images`
# ----- #
# Reset `all_images`
if os.path.exists("./all_images"):
    shutil.rmtree("./all_images")
os.makedirs("./all_images")

# Retrieve all pdf names in `paper_pool`
pdf_names = [f for f in os.listdir("./paper_pool") if f.endswith(".pdf")]

# Call `process_pdf` for each pdf
for pdf_name in pdf_names:
    process_pdf(pdf_name)
# ----- #


# ----- #
# Stage 2: Transport all information from `all_images` to `all_responses`
# ----- #
# Reset `all_responses`
if os.path.exists("./all_responses"):
    shutil.rmtree("./all_responses")
os.makedirs("./all_responses")

def _f(idx_thread, image_path, prompt):
    print(f"Thread {idx_thread} Started")
    process_image(image_path, prompt)
    print(f"Thread {idx_thread} Ended")

# Define all parallel tasks
tasks = []
idx_thread = 0
for pdf_folder in os.listdir("./all_images"):
    pdf_folder_path = os.path.join("./all_images", pdf_folder)
    if os.path.isdir(pdf_folder_path):
        for image_file in os.listdir(pdf_folder_path):
            image_path = os.path.join(pdf_folder_path, image_file)
            tasks.append((idx_thread, image_path, PROMPT))
            idx_thread += 1

# Execute with 100 concurrent threads
with ThreadPoolExecutor(max_workers=100) as executor:
    futures = [executor.submit(_f, *task) for task in tasks]
    for future in tqdm.tqdm(as_completed(futures), total=len(futures)):
        future.result()
# ----- #


# ----- #
# Stage 3: Scan `all_responses`, open all the images that has YES in it with PILLOW image.show()
# ----- #
for pdf_folder in os.listdir("./all_responses"):
    pdf_folder_path = os.path.join("./all_responses", pdf_folder)
    if os.path.isdir(pdf_folder_path):
        for response_file in os.listdir(pdf_folder_path):
            if response_file.endswith(".txt"):
                response_path = os.path.join(pdf_folder_path, response_file)

                with open(response_path, "r", encoding="utf-8") as f:
                    content = f.read()

                if "YES" in content:
                    print("FOUND!")
                    image_path = os.path.join("./all_images", pdf_folder, response_file.replace(".txt", ".png"))
                    img = Image.open(image_path)
                    img.show()
# ----- #
