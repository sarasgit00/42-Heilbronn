import json
from typing import Any
from pydantic import ValidationError
from src.models import PromptTest, FunctionDefinition


def read_json_file(filepath: str) -> Any:
    """
    Reads a JSON file from the given filepath and returns its parsed content.
    Handles FileNotFoundError and JSONDecodeError gracefully.
    """
    try:
        with open(filepath, "r") as file:
            data = json.load(file)

            # valudating the structure quickly with pydantic, sicherheitscheck:
            # isinstance checks if data is from datatype list
            if isinstance(data, list) and len(data) > 0:
                # wir pruefen einfach, ob JIRGENDWAS nach prompt oder
                # funktion aussieht:
                first_item = data[0]
                if "prompt" in first_item:
                    return [PromptTest(**item).model_dump() for item in data]
                # Wenn es kein Prompt ist, gehen wir DAVON AUS, das es eine
                # funktion sein MUSS:
                elif isinstance(first_item, dict):
                    return [
                        FunctionDefinition(**item).model_dump()
                        for item in data
                    ]
            # return[PromtTest(**item)...] is a list comprehension (verkuerzte
            # schleife)
            # item in our case is our data(list) an item is for ex. {"prompt":
            # "Greet shrek"}
            # **item: unpacking from {"prompt": "Greet shrek"} as...
            # ...argument prompt="Greet shrek"
            # PromptTest() pydantic class checks if word prompt exist and
            # creates safe object
            # .model_dump() turns pydantic obj immediately to normal dict again

            return data

    except FileNotFoundError:
        print(f"Error: File {filepath} not found.")
        return None
    except (json.JSONDecodeError, ValidationError):
        print(
            f"Error: File {filepath} contains broken JSON or invalid schema."
        )
        return None
