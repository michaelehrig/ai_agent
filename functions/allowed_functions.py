import os
import subprocess
import typing

from config import MAX_CHARS
from google.genai import types

def get_dict_content(working_directory: str, directory: str = ".") -> str:
    """
    Looks through the content of the directory.

    Parameters
    ----------
    working_directory : str or path like
        The working directory that the agent is allowed to work in.
    directory : str, optional
        path to the directory

    Returns
    -------
    str
        Content of the folder or error message.
    """
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    
    # Check location
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    # return error strings
    if valid_target_dir == False:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if os.path.isdir(target_dir) == False:
        return f'Error: "{directory}" is not a directory'
    
    # Compile the content of the directory into a list with name, size and whether it is a file or directory
    content = os.listdir(path=target_dir)
    content_list = ""
    for entry in content:
        entry_path = os.path.normpath(os.path.join(target_dir, entry))
        entry_size = os.path.getsize(entry_path)
        entry_is_dir = os.path.isdir(entry_path)
        content_list += "- " + entry + ": file_size=" + str(entry_size) + " bytes, is_dir=" + str(entry_is_dir) + "\n"    
    return content_list

# Instruct the API what get_files_info does and how to access it
schema_get_dict_content = types.FunctionDeclaration(
    name="get_dict_content",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)



def read_file(working_directory: str, file_path: str) -> str:
    """
    Reads file.

    Parameters
    ----------
    working_directory : str or path like
        The working directory that the agent is allowed to work in.
    file_path : str
        path to the file

    Returns
    -------
    str
        The content of the file or error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
    except:
        return f'Error: "{working_directory}" is not a directory'
    try:
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    except:
        return f'Error: "{file_path}" cannot be found'

    # Check location and validity of the target
    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    target_is_file = os.path.isfile(target_file)

    # return error strings
    if valid_target_dir == False:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if target_is_file == False:
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    # read first MAX_CHARS characters
    with open(target_file, "r") as f:
        file_content_string = f.read(MAX_CHARS)
        
        # Check if whole file read...
        if f.read(1):
            content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return file_content_string


# Instruct the API what get_file_content does and how to access it
schema_read_file = types.FunctionDeclaration(
    name="read_file",
    description="Read content of a specified file relative to the working directory, providing the content as a string",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path of files, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)



def write_file(working_directory: str, file_path: str, content: str) -> str:
    """
    Write content to a file.

    Parameters
    ----------
    working_directory : str or path like
        The working directory that the agent is allowed to work in.
    fire path : str
        path to the file to be written
    content: str
        content to write into the file

    Returns
    -------
    str
        Content of the folder or error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
    except:
        return f'Error: "{working_directory}" is not a directory'
    try:
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    except:
        return f'Error: "{file_path}" cannot be found'
    
    # Check validity of path
    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    target_is_dir = os.path.isdir(target_file)

    # return error strings
    if valid_target_dir == False:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if target_is_dir == True:
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    # make sure that directory of new file exists
    file_dir = os.path.dirname(target_file)
    os.makedirs(file_dir, mode=0o777, exist_ok=True)

    # write content
    with open(target_file, "w") as f:
        try:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        except:
            return f'Error: Could not write to "{file_path}"'    

# Instruct the API what get_files_info does and how to access it 
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content into a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to the file that should be written relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that should be written into the file.",
            ),
        },
    ),
)



def append_file(working_directory: str, file_path: str, content: str) -> str:
    """
    Append content to a file.

    Parameters
    ----------
    working_directory : str or path like
        The working directory that the agent is allowed to work in.
    fire path : str
        path to the file to be written
    content: str
        content to write into the file

    Returns
    -------
    str
        Content of the folder or error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
    except:
        return f'Error: "{working_directory}" is not a directory'
    try:
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    except:
        return f'Error: "{file_path}" cannot be found'
    
    # Check validity of path
    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    target_is_dir = os.path.isdir(target_file)

    # return error strings
    if valid_target_dir == False:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if target_is_dir == True:
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    # make sure that directory of new file exists
    file_dir = os.path.dirname(target_file)
    os.makedirs(file_dir, mode=0o777, exist_ok=True)

    # write content
    with open(target_file, "a") as f:
        try:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        except:
            return f'Error: Could not write to "{file_path}"'    

# Instruct the API what get_files_info does and how to access it 
schema_append_file = types.FunctionDeclaration(
    name="append_file",
    description="Append content to a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to the file that should be appended relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that should be added to the file.",
            ),
        },
    ),
)



def run_file_python(working_directory: str, file_path: str, args: dict = None) -> str:
    """
    Run a Python file.

    Parameters
    ----------
    working_directory : str or path like
        The working directory that the agent is allowed to work in.
    fire path : str
        path to the file to be written
    args: dictionary, optional
        dictionary of python file arguments

    Returns
    -------
    str
        Standard output of the exectured file or error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
    except:
        return f'Error: "{working_directory}" is not a directory'
    try:
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    except:
        return f'Error: "{file_path}" cannot be found'
    
    # Check validity of path
    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    target_is_file = os.path.isfile(target_file)

    # return error strings
    if valid_target_dir == False:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if target_is_file == False:
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if file_path.endswith('.py') == False:
        return f'Error: "{file_path}" is not a Python file'
    
    # create dictionary for subprocess to run target_file
    command = ["python", target_file]
    if args != None:
        command.extend(args)
    
    # try to run target_file
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    except Exception as e:
        return f"Error: executing Python file: {e}"

    # Assemble output of executed file or return corresponding errors
    output = ""
    if result.returncode != 0:
        output += "Process exited with code X" + "\n"
    if result.stdout == None and result.stderr == None:
        output += "No output produced"
    else:
        output += "STDOUT:" + result.stdout + "\n"
        output += "STDERR:" + result.stderr
    return output

# Instruct the API what get_files_info does and how to access it 
schema_run_file_python = types.FunctionDeclaration(
    name="run_file_python",
    description="Allows to run a python file, providing file path and parameters",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path of files, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of arguments given to the python file",
                items=types.Schema(type=types.Type.STRING),
            ),
         },
    ),
)



available_functions = types.Tool(
    function_declarations=[schema_get_dict_content, schema_read_file, schema_write_file, schema_append_file, schema_run_file_python],
)

function_map = {
    "get_dict_content": get_dict_content,
    "read_file": read_file,
    "write_file": write_file,
    "append_file": append_file,
    "run_file_python": run_file_python,
}
