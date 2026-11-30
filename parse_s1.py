import argparse
import os
import re

from jsonl_utils import page_image, read_jsonl_file, save_to_jsonl, user_text


def parse_predictions(documents, predictions):
    # A numbered image can be used for several questions.
    by_question = {}
    for entry in predictions:
        match = re.search(r"answer to the following question '(.*?)'\? Use the box ID near the red box to", user_text(entry), re.DOTALL)
        if match is None:
            raise ValueError("The prediction prompt does not contain the Doc-CoB S1 question.")
        key = (os.path.normpath(page_image(entry)), match.group(1))
        if key in by_question:
            raise ValueError(f"Duplicate prediction for {key!r}")
        reply = next((m["content"] for m in reversed(entry["messages"]) if m["role"] == "assistant"), None)
        if reply is None:
            raise ValueError(f"Missing assistant response for {key!r}")
        by_question[key] = [{"idx": int(x)} for x in re.findall(r"<id>(\d+)</id>", reply)]

    for entry in documents:
        key = (os.path.normpath(entry["s1_image"]), user_text(entry))
        if key not in by_question:
            raise ValueError(f"Missing prediction for {key!r}")
        entry["s1_result"] = by_question.pop(key)
    if by_question:
        raise ValueError(f"Unmatched prediction for {next(iter(by_question))!r}")
    return documents


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Match S1 model predictions to the original document records.")
    parser.add_argument("documents", help="Original document JSONL")
    parser.add_argument("predictions", help="S1 records with user and assistant messages and a numbered image path")
    parser.add_argument("output", help="Document JSONL with selected box IDs")
    args = parser.parse_args()
    save_to_jsonl(parse_predictions(read_jsonl_file(args.documents), read_jsonl_file(args.predictions)), args.output)
