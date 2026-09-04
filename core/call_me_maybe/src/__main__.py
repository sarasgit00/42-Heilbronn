import sys
import json
import os  # for system operations per code like create directory
from llm_sdk.llm_sdk import Small_LLM_Model
from src.file_reader import read_json_file
from src.parser import parse_llm_output
from src.decoder import generate_with_constraint


if __name__ == "__main__":

    # default files
    input_callingtests_file = "data/input/function_calling_tests.json"
    function_definition_file = "data/input/functions_definition.json"
    output_file = "data/output/function_calling_results.json"

    # in case evaluator wants to test his own testfile etc.
    # redirection of dateipfad, after the --input in terminal
    runcommand_len = len(sys.argv)
    for i in range(runcommand_len):
        if (
            sys.argv[i] == "--functions_definition"
            and (i + 1) < runcommand_len
        ):
            function_definition_file = sys.argv[i + 1]
        if sys.argv[i] == "--input" and (i + 1) < runcommand_len:
            input_callingtests_file = sys.argv[i + 1]
        if sys.argv[i] == "--output" and (i + 1) < runcommand_len:
            output_file = sys.argv[i + 1]

    tests_data = read_json_file(input_callingtests_file)
    # test data like {'prompt': 'What is the sum of 2 and 3?'},
    # {'prompt': 'What is the sum of 265 and 345?'} from the json file
    # so we save all test prompts into a list, its a list of dicts now

    functions_data = read_json_file(function_definition_file)

    if not tests_data or not functions_data:
        print(
            "Error: Could not load input files correctly."
            "Exiting program gracefully."
        )
        sys.exit(1)

    allowed_names = [fn["name"] for fn in functions_data if "name" in fn]

    print("Start Ai Model...\n")
    llm = Small_LLM_Model()

    results_list = []

    # now we go through the list of prompts:
    for i in range(len(tests_data)):
        # we take the value to the key prompt from the dict
        prompt = tests_data[i]["prompt"]

        # briefing part: (who are you, what rules etc.)
        # json.dumps() = der Ubersetzer. ( dumps steht für
        # dump string (== text erstellen)). er nimmt die python
        # liste functions_data und ubersetzt sie in einen sauberen
        # json Textblock, den das ai modell lesen und verstehen kann.
        system_instructions = (
            "You are a helpful assistant with access to the following"
            f"functions\n {json.dumps(functions_data)}\n"
            "To answer the user prompt, you MUST call the correct function. "
            "Output ONLY a JSON object with the function name and arguments.\n"
        )

        # we stick the briefing and user question together
        full_prompt = f"{system_instructions}\n\nUser: {prompt}\nAssistant:"

        print(f"\n--- Test {i+1}: {prompt} ---")

        readable_text = generate_with_constraint(
            llm, full_prompt, allowed_names, max_tokens=100
        )

        print(f"Ai Answer: {readable_text}")

        parsed_json = parse_llm_output(readable_text)

        results_list.append(
            {
                "prompt": prompt,
                "fn_name": parsed_json["name"],
                "args": parsed_json["parameters"],
            }
        )

    # after for loop creating and saving all the things into a json file
    print(f"\nSave all results in: {output_file}")
    output_file = "data/output/function_calling_results.json"

    # dirname removes the filename from the datapath:
    # "data/output/function_calling_results.json"
    # -> "data/output"
    # makedirs: creates directorieS if data and or output dont exist
    # exist_ok = true: is it okay if the directories already exist? yeah
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "w") as file:
            json.dump(results_list, file, indent=2)
    except FileNotFoundError:
        print(f"No such file or directory: {output_file}")
