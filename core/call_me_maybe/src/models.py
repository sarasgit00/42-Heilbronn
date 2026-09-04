from typing import Any
from pydantic import BaseModel


# pydantic classes for validation, u tell pydantic: A test prompt has to
# have a key called prompt
class PromptTest(BaseModel):
    """
    Pydantic model for validating natural language prompts from test files.
    """

    prompt: str


# and btw pydantic; a function definition has to have these 4 keys:
class FunctionDefinition(BaseModel):
    """
    Pydantic model for validating the schema of available functions and their
    parameters.
    """

    name: str
    description: str
    parameters: dict[str, Any]
    returns: dict[str, Any]
