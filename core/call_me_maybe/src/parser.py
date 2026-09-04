import json
from typing import Any


def parse_llm_output(text: str) -> dict[str, Any]:
    """
    Tries to extract and parse the JSON from the raw LLM output text.
    Ensures the final structure always matches Chapter V.4 requirements.
    """
    clean_text = text.strip()

    # to clean it up from the output if ai needs to use these ````
    if "```json" in clean_text:
        clean_text = clean_text.split("```json")[1].split("```")[0].strip()
    elif "```" in clean_text:
        clean_text = clean_text.split("```")[1].split("```")[0].strip()

    # first we split the text where we see ```json into 2 parts
    # then because of the [1] we keep the second part of the text only which
    # means that [0] so: "heres ur answer" for example by the ai,
    # which is unecessary, is getting thrown away. and then we split 2 parts
    # again but this time we cut the "i hope i could help you" away

    # trying to load the clean text as json
    try:
        # tRICK: raw_decode only reads the first valid json
        # and ignores the whole 100-token-waste, which stands behind the '}'
        data, _ = json.JSONDecoder().raw_decode(clean_text)

        if isinstance(data, dict):
            # Wir fangen auch ab falls die ai  "function" statt "name"
            # oder "arguments" statt "parameters" geschrieben hat
            name = (
                data.get("name")  # get() searches for the key "name"...
                or data.get("function")  # ...and takes its value
                or data.get("function_name")
                or data.get("function_call")
                or ""
            )
            params = data.get("parameters") or data.get("arguments") or {}
            return {"name": str(name), "parameters": params}
    except json.JSONDecodeError:
        pass

    # fallback, if ai without constrained decoding generates unreadable text:
    return {"name": "error_parsing", "parameters": {}}
