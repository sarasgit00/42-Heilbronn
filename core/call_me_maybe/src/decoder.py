from typing import Any
import numpy as np


# constrained decoding so the answer in json output has to start with "{"
def generate_with_constraint(
    llm: Any,
    prompt_text: str,
    allowed_functions: list[str],
    max_tokens: int = 100,
) -> str:
    """
    Generates structured JSON output token-by-token using constrained decoding.
    Forces the response to start with '{' and stops exactly when all
    braces are closed.
    """
    input_ids = llm.encode(prompt_text)[0].tolist()
    open_brace_id = llm.encode("{")[0].tolist()[0]
    # to list wandelt den tensor ( zb. tensor([[12, 34, 56]])  )
    # in eine normale liste um. durch encode bekommen wir einen tensor zuruck
    # with [0] u simply take one (and the only list in these cases) list
    # brace id needs additional [0] to just take the number

    # encoding function names to tokens and saving in allowed_fct_list
    allowed_func_ids = []
    for fn in allowed_functions:
        fn_tokens = llm.encode(fn)[0].tolist()
        if fn_tokens:
            allowed_func_ids.append(fn_tokens[0])

    generate_ids: list[int] = []
    brace_count = 0
    in_function_name_step = False

    # for every token theres gonna be a list of 150.000 logits, to
    # figure out which token follows next (logits are probabilities of which
    # word is gonna follow next and the list gets recreated after every token
    # because there are new probabilities)
    # greedy decoding: choses word with highest probability(highest logitvalue)
    # EOS = end of sentence
    for i in range(max_tokens):
        logits = llm.get_logits_from_input_ids(input_ids)

        if i == 0:
            next_token_id = open_brace_id
        else:
            current_text = llm.decode(generate_ids)
            if (
                '"name": "' in current_text or '"function": "' in current_text
            ) and not in_function_name_step:
                in_function_name_step = True
                constrained_logits = [-np.inf] * len(logits)
                for valid_id in allowed_func_ids:
                    constrained_logits[valid_id] = logits[valid_id]
                logits = constrained_logits

            next_token_id = logits.index(max(logits))
            # hoechste wahrscheinlichkeit, zugehoeriger index in der logitslist

        if next_token_id == llm._tokenizer.eos_token_id:
            break

        generate_ids.append(next_token_id)
        input_ids.append(next_token_id)

        # wir decoden kurz das einzelne token, damit uns leerzeichen egal sind:
        token_text = llm.decode([next_token_id])

        # wenn eine klammer aufgeht: count +1
        if "{" in token_text:
            brace_count += token_text.count("{")
        # wenn eine klammer zugeht: count -1
        elif "}" in token_text:
            brace_count -= token_text.count("}")

        # sobald alle braces wieder zu sind (count == 0) brechen wir ab
        if brace_count == 0 and i > 0:
            break

    return str(llm.decode(generate_ids))
