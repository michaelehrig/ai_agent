import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import system_prompt, model_name

from functions.call_function import call_function, available_functions


def generate_response(client: genai.Client, messages: list):
    """
    Generates response from client with current set of messages.

    Parameters
    ----------
    client : genai.Client
        Client used.
    message : list
        list of messages used

    Returns
    -------
    response
        response from the model.
    """
    response = client.models.generate_content(
        model=model_name, 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], 
            system_instruction=system_prompt,
        ),
    )
    return response


def main():
    load_dotenv()
    
    # Obtain API key
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("Api key not found!")

    # Initiate gemini client
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")

    # check for user_prompt and check --verbose mode
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    user_prompt = args.user_prompt

    # Compile user prompt as message
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    # To make sure that the system terminates, we limit to a total of 20 function executions
    for _ in range(20):
        # get response with current messages from gemini
        response = generate_response(client, messages)
        
        # take the candidates from the response and append them to the current list of messages
        candidates = response.candidates
        if candidates:
            for candidate in candidates:
                messages.append(candidate)

        # check whether there was any meta data found with the response
        meta_data = response.usage_metadata
        if meta_data == None:
            raise RuntimeError("No Meta-data found!")
        else:
            # if verbose mode is active list the prompt and the number of tokens used
            if args.verbose:
                print("User prompt: " + user_prompt)
                print("Prompt tokens: " + str(meta_data.prompt_token_count))
                print("Response tokens: " + str(meta_data.candidates_token_count))
        
        # get the list of function calls from the response
        function_call_list = response.function_calls
        function_responses = []
        
        if function_call_list != None:
            for function_call in function_call_list:
                function_call_result = call_function(function_call)
                # Check whether the function produced a result
                if type(function_call_result.parts[0].function_response) == None:
                    raise TypeError(f"Response of wrong type")
                else:
                    # append to list of function responses
                    function_responses.append(function_call_result.parts[0])
                    if args.verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
            # add the function responses to the messages list
            messages.append(types.Content(role="user", parts=function_responses))
        
        else:
            # if there were no new function calls, print the response of the client
            print("Response:")
            print(response.text)
            break
    else:
        # if loop terminated let user know that the client did not get to a final response
        print("Agent did not reach a final response!")
        sys.exit(1)

        
if __name__ == "__main__":
    main()

