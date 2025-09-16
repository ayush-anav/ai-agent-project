import os
import subprocess
import sys 
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    abs_path = os.path.abspath(working_directory)
    target_path = os.path.abspath(os.path.join(abs_path, file_path))
    
    if not (abs_path == target_path or target_path.startswith(abs_path + os.sep)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    elif not os.path.exists(target_path):
        return f'Error: File "{file_path}" not found.'
    elif not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    # this means we are in the working directory
    # the target_path exists
    # and the file ends with .py
    # file_path = file
    try:
        cmd = [sys.executable, file_path, *args]
        completed = subprocess.run(cmd, cwd=abs_path, capture_output=True, text=True, timeout=30)
        
        out = completed.stdout or ""
        err = completed.stderr or ""
        parts = []
        
        if out:
            parts.append(f"STDOUT: {out}".rstrip())
        if err:
            parts.append(f"STDERR: {err}".rstrip())
        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")
        return "\n".join(parts) if parts else "No output produced."
    
    except Exception as e:
        return f"Error: executing Python file: {e}"


# SCHEMA for get_files_info, agent uses this to know what the func is
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Uses subprocesses to run the file, it uses checks to determine if its a python file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            #file_path
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path where the file should exist, if it does not, a file will be created.",
            ),
            #args
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The commands or files that will be executed.",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                )
            ),
        },
        required=["file_path"],
    ),
)