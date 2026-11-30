import json


def read_jsonl_file(filepath):
    data = []
    with open(filepath, 'r', encoding='utf-8') as file:
        for line in file:
            if not line.strip():
                continue
            if not data and line.lstrip().startswith("["):
                file.seek(0)
                return json.load(file)
            data.append(json.loads(line))
    return data

def user_text(record):
    if "messages" in record:
        return next(message["content"] for message in record["messages"] if message["role"] == "user")
    return record["conversations"][0]["value"]

def page_image(record):
    return record["images"][0] if "images" in record else record["image"]

def model_input(prompt, image):
    return {"messages": [{"role": "user", "content": prompt}], "images": [image]}

def save_to_jsonl(list_of_dicts, filename):
    if not isinstance(list_of_dicts, list) or not all(
        isinstance(d, dict) for d in list_of_dicts
    ):
        raise ValueError("Input must be a list of dictionaries")

    with open(filename, "w", encoding="utf-8") as file:
        for dictionary in list_of_dicts:
            json_line = json.dumps(dictionary, ensure_ascii=False)
            file.write(json_line + "\n")
