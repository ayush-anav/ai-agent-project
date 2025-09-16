import os
from google.genai import types
# FIX: import from config
MAX_CHARS = 10000

def get_file_content(working_directory, file_path="."):
    try:
        abs_dir = os.path.abspath(working_directory)

        abs_target = os.path.abspath(os.path.join(abs_dir, file_path))

        if not (abs_dir == abs_target or abs_target.startswith(abs_dir + os.sep)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        elif not os.path.isfile(abs_target):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # read file, if the len of file is more than 10,000 chars, return trucated.
        with open(abs_target) as f:
            content = f.read()
            if len(content) > MAX_CHARS:
                return f'[...File "{file_path} truncated at 10000 characters"]'
            return content
    except Exception as e: 
        return f'Error: {e}'




# SCHEMA for get_files_info, agent uses this to know what the func is
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists the content of the files in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
        required=["file_path"],
    ),
)