import argparse
import os
from pathlib import Path
import uuid

from PIL import Image, ImageDraw
from jsonl_utils import model_input, page_image, read_jsonl_file, save_to_jsonl, user_text

Image.MAX_IMAGE_PIXELS = 933120000

visual_template = "{question} The answer is most likely within the red box. Answer the question using a single word or phrase."

def mask_image(image_path, coordinates_list, save_folder):
    img = Image.open(image_path).convert("RGBA")
    width, height = img.size

    base_name = os.path.basename(image_path)
    name, ext = os.path.splitext(base_name)

    os.makedirs(save_folder, exist_ok=True)

    draw = ImageDraw.Draw(img)

    min_side = min(width, height)
    outline_width = max(1, int(min_side * 0.002))

    outline_color = (255, 0, 0)
    for bbox in coordinates_list:
        draw.rectangle(bbox, outline=outline_color, width=outline_width)

    unique_suffix = str(uuid.uuid4())
    new_file_name = f"{unique_suffix}_{name}{ext}"
    save_path = os.path.join(save_folder, new_file_name)

    if ext.lower() in (".jpg", ".jpeg"):
        img=img.convert('RGB')
    img.save(save_path)

    return save_path


def prepare_record(item, image_dir="images"):
    question = user_text(item)
    image = page_image(item)
    if "new_total_boxes" not in item:
        if item.get("draw_box"):
            image = mask_image(image, item["draw_box"], image_dir)
        return model_input(question, image)

    boxes = item["new_total_boxes"]
    selected = [box["idx"] for box in item["s1_result"]]
    if not selected or any(idx < 1 or idx > len(boxes) for idx in selected):
        return model_input(question + " Answer the question using a single word or phrase.", image)

    coordinates = [boxes[idx - 1] for idx in selected]
    return model_input(visual_template.format(question=question), mask_image(image, coordinates, image_dir))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare focused answering prompts and highlight the selected boxes.")
    parser.add_argument("input", help="Released S2 annotations or documents with s1_result")
    parser.add_argument("output", help="S2 model inputs (JSONL)")
    parser.add_argument("--image-dir", help="Destination for highlighted pages (default: images/ beside the output JSONL)")
    args = parser.parse_args()
    image_dir = args.image_dir or Path(args.output).parent / "images"
    save_to_jsonl([prepare_record(record, image_dir) for record in read_jsonl_file(args.input)], args.output)
