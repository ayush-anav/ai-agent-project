import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from call_function import call_function

MAX_ITERS = 20

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY not set")
    sys.exit(1)

# Base System Prompt
system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. 
You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. 
You do not need to specify the working directory in your function calls 
as it is automatically injected for security reasons.
"""

# Available Functions
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)


def generate_content(client, messages, verbose):
    """One step of LLM reasoning"""
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    return response


def main():
    client = genai.Client(api_key=api_key)
    args = sys.argv[1:]

    # no instruction given
    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    verbose = "--verbose" in args
    prompt_parts = [a for a in args if a != "--verbose"]
    user_prompt = " ".join(prompt_parts)

    # conversation history
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    if verbose:
        print(f"User prompt: {user_prompt}")

    for i in range(MAX_ITERS):
        try:
            response = generate_content(client, messages, verbose)
        except Exception as e:
            print(f"Error in generate_content: {e}")
            break

        done = False

        # iterate over candidates (usually 1)
        for candidate in response.candidates:
            if verbose:
                print("Candidate received.")

            # add assistant response to messages
            messages.append(candidate.content)

            for part in candidate.content.parts:
                if part.function_call:
                    # Function call
                    if verbose:
                        print(f"Function call: {part.function_call}")

                    function_call_result = call_function(part.function_call, verbose)

                    if (
                        not function_call_result.parts
                        or not function_call_result.parts[0].function_response
                        or not function_call_result.parts[0].function_response.response
                    ):
                        raise RuntimeError("Fatal: function call returned no response")

                    tools_response = function_call_result.parts[0].function_response.response

                    if verbose:
                        print(f"-> {tools_response}")

                    # Append the tool response to messages so the LLM sees it
                    messages.append(function_call_result)

                elif part.text:
                    # Final answer
                    print("Final response:")
                    print(part.text)
                    done = True

        if done:
            break
    else:
        print(f"Maximum iterations ({MAX_ITERS}) reached.")


if __name__ == "__main__":
    main()
