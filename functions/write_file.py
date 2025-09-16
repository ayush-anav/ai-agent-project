import os
from google.genai import types

def write_file(working_directory, file_path, content):
    abs_path = os.path.abspath(working_directory)
    target_path = os.path.abspath(os.path.join(abs_path, file_path)) 
    
    if not (abs_path == target_path or target_path.startswith(abs_path + os.sep)):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    try:
        os.makedirs(os.path.dirname(target_path), exist_ok = True)
        with open(target_path, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as write_error:
        return f"Error: {write_error}"

    os.makedirs(os.path.dirname(target_path), exists_ok = True)


# SCHEMA for get_files_info, agent uses this to know what the func is
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Determines whether a file exists in a directory, if not then writes a new file with the contents passed in.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        # params of the func
        properties={
            "file_path": types.Schema(
                #file_path
                type=types.Type.STRING, 
                description="The path where the file should exist, if it does not, a file will be created.",
            ),
            "content": types.Schema(
                #content
                type=types.Type.STRING,
                description="The content that will be put in the file",
            )
        },
        required=["file_path", "content"],
    ),
)