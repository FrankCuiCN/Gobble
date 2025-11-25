import os
import pypdfium2 as pdfium


def process_pdf(pdf_name):
    # Define `target_folder`
    target_folder = os.path.join("./all_images", pdf_name)

    # Define `pdf_content`
    pdf_content = pdfium.PdfDocument(os.path.join("./paper_pool", pdf_name))

    # Create the folder for all images
    os.makedirs(target_folder, exist_ok=True)

    # Process the pdf page-by-page
    for idx_page, page_content in enumerate(pdf_content):
        # DEBUGGING START: Apply a temporary page limit (in development)
        if idx_page >= 5:
            break
        # DEBUGGING END

        img = page_content.render(scale=300.0 / 72.0)  # Note: `scale` is `dpi / 72.0`
        img = img.to_pil()

        # Resize so the longer side becomes 1024
        w, h = img.size
        if w > h:
            img = img.resize((1024, int(h * 1024 / w)))
        else:
            img = img.resize((int(w * 1024 / h), 1024))

        # Update dimensions
        w, h = img.size

        # Crop into three parts
        img_a = img.crop((0, 0, w, h // 2))           # 0% to 50%
        img_b = img.crop((0, h // 4, w, 3 * h // 4))  # 25% to 75%
        img_c = img.crop((0, h // 2, w, h))           # 50% to 100%

        # After cropping (inside the loop):
        img_a.save(os.path.join(target_folder, f"{idx_page}_a.png"))
        img_b.save(os.path.join(target_folder, f"{idx_page}_b.png"))
        img_c.save(os.path.join(target_folder, f"{idx_page}_c.png"))


# Note: It is helpful to test for individual components before connecting them together
if __name__ == "__main__":
    process_pdf("my_pdf.pdf")
