import os
# Use Ollama library to interact with model:
from ollama import chat, ChatResponse, Client


MODEL_NAME = "llama3.1:8b"
# OLLAMA_URL = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
OLLAMA_URL = os.getenv("OLLAMA_HOST", "http://128.2.220.1:11434")

# Initialize the OpenAI client
client = Client(host=OLLAMA_URL)


def get_language(post: str) -> str:
    context = """\
You are a language classifier. Detect the language of the input text and reply only with the English name of that language.
"""
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": context},
            {"role": "user", "content": post}
        ]
    )
    print(f'This is response.message.content: {response.message.content}')

    return response.message.content
    
def get_translation(post: str) -> str:
    context = """\
  You are a translation assistant. Translate the text to English.
  Output only the translated sentence. Do not explain or comment.
"""
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": context},
            {"role": "user", "content": post}
        ]
    )

    return response.message.content

# def query_llm_robust(post: str) -> tuple[bool, str]:
#     """
#     Returns (is_english, text).
#       - If English: (True, original_post)
#       - If not English and translation looks valid: (False, translation)
#       - On any bad/unexpected output or exception: (False, original_post)
#     """
#     try:
#         print(f"Processing post: {post}")
#         language = get_language(post)

#         print(f'This is language: {language}')

#         # language must be a non-empty string
#         if not isinstance(language, str) or not language.strip():
#             # Unexpected text or type -> treat as not English
#             is_english = False
#         else:
#             is_english = language.strip().lower() == "english"

#         if is_english:
#             return True, post

#         # Not English (or unknown) -> try translation
#         translation = get_translation(post)

#         if isinstance(translation, str) and translation.strip():
#             return False, translation
#         else:
#             # Unexpected translation -> fallback
#             return False, post

#     except Exception:
#         # Any exception -> be safe and keep original
#         return False, post
    
def query_llm_robust(post: str) -> tuple[bool, str]:
    """
    Returns (is_english, text).
      - If English: (True, original_post)
      - If not English and translation looks valid: (False, translation)
      - On any bad/unexpected output or exception: (False, original_post)
    """
    try:
        lang_return = get_language(post)

        # language must be a non-empty string
        if not isinstance(lang_return, str) or not (lang := lang_return.strip().lower()):
            # Unexpected text or type -> treat as not English
            is_english = False
        else:
            is_english = ("enligh" in lang.split()
                          or lang == "en"
                          or lang.startswith("en-") )

        if is_english:
            return True, post

        # Not English (or unknown) -> try translation
        translation = get_translation(post)

        # The translation is string and non-empty
        if isinstance(translation, str) and translation.strip():
            return False, translation
        else:
            # Unexpected translation -> fallback

            return False, post + "(translation failed)"

    except Exception:
        # Any exception -> be safe and keep original
        return False, post
    

    

# get_translation = query_llm_robust
translate_content = query_llm_robust

# if __name__ == "__main__":
#     print(translate_content("Bonjour tout le monde"))  # Expected: (False, "Hello everyone")