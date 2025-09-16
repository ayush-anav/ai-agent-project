import os
from google.genai import types
def get_files_info(working_directory, directory="."):
    try:
        # gets the absolute path of working directory
        abs_work = os.path.abspath(working_directory)
        
        # builds the target path using absolute working dir path + directory, resolves the path 
        # we want to target, if its ./ or ../ (bad)
        abs_target = os.path.abspath(os.path.join(abs_work, directory))
        
        # if the 2 variables match OR the target is the working directory, then we allow operations.
        if not (abs_target == abs_work or abs_target.startswith(abs_work + os.sep)):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # if that is not even a directory, what are we doing here?
        elif not os.path.isdir(abs_target):
            return f'Error: "{directory}" is not a directory'
        
        # fills list with items from dir
        file_items = []
        for item in os.listdir(abs_target):
            file_path = abs_target + os.sep + item
            file_items.append(f"- {item}: file_size={os.path.getsize(file_path)} bytes, is_dir={os.path.isdir(file_path)}")
        return "\n".join(file_items)
    
    except Exception as e:
        return f"Error: operation failed. {e}"       


# SCHEMA for get_files_info, agent uses this to know what the func is
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)