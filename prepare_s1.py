import argparse
import copy

from PIL import Image
from jsonl_utils import model_input, page_image, read_jsonl_file, save_to_jsonl, user_text

template = """Which red box in the given image contains the answer to the following question '{question}'? Use the box ID near the red box to answer the question.
Below is the correspondence between box ID and box coordinates: {ocr_json}."""

box_id_template = "<id>{idx}</id>"

bbox_template = """<box>[[{x1}, {y1}, {x2}, {y2}]]</box>"""

def normalize_box(bbox, width, height):
    bbox[0] = int((bbox[0] / width) * 1000)
    bbox[1] = int((bbox[1] / height) * 1000)
    bbox[2] = int((bbox[2] / width) * 1000)
    bbox[3] = int((bbox[3] / height) * 1000)
    return bbox

def process_id_2_coord(bbox):
    new_json = {}
    for index, item in enumerate(bbox):
        new_json[box_id_template.format(idx = index + 1)] = bbox_template.format(
            x1 = item[0],
            y1 = item[1],
            x2 = item[2],
            y2 = item[3],
        )
    return new_json

def normalize_box_list(bbox_list, width, height):
    result = []
    for box in bbox_list:
        result.append(normalize_box(box, width, height))
    return result


def prepare_record(record):
    if "new_total_boxes" not in record:
        return model_input(user_text(record), page_image(record))
    with Image.open(page_image(record)) as page:
        width, height = page.size
    boxes = normalize_box_list(copy.deepcopy(record["new_total_boxes"]), width, height)
    question = user_text(record)
    prompt = template.format(question=question, ocr_json=process_id_2_coord(boxes))
    return model_input(prompt, record["s1_image"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build S1 prompts for pages with numbered candidate boxes.")
    parser.add_argument("documents", help="Released S1 annotations or source documents (JSON array or JSONL)")
    parser.add_argument("output", help="S1 model inputs (JSONL)")
    args = parser.parse_args()
    save_to_jsonl([prepare_record(record) for record in read_jsonl_file(args.documents)], args.output)
