import ollama

MODEL_NAME = "llama3.2:latest"

def ask_ollama(prompt:{chat}):
    response=ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role":"user",
                "content":prompt

            }
        ]
    )
    print(response)
    return response["message"]["content"]