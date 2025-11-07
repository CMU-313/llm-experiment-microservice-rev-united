from src.translator import translate_content


def test_chinese():
    is_english, translated_content = translate_content("这是一条中文消息")
    assert is_english == False
    assert translated_content == "This is a Chinese message"

def test_llm_normal_response():
    pass

def test_llm_gibberish_response():
    pass

# Collab Tests

from mock import patch

# Use the module where query_llm_robust resolves its helpers.
# This makes the patch path correct whether we're in a notebook (__main__)
# or a normal Python module.

query_llm_robust = translate_content


MOD = query_llm_robust.__module__

def test_unexpected_language():
    # get_language returns a non-string; translation is valid
    with patch(f'{MOD}.get_language') as mock_get_language, \
         patch(f'{MOD}.get_translation') as mock_get_translation:
        mock_get_language.return_value = 123  # unexpected type
        mock_get_translation.return_value = "Here is your first example."

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 0: Unexpected language non-string - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Here is your first example."

def test_unexpected_language_and_translation():
    with patch(f'{MOD}.get_language') as mock_get_language, \
         patch(f'{MOD}.get_translation') as mock_get_translation:
        # Simulate unexpected output from get_language (not a string)
        mock_get_language.return_value = None
        # Simulate unexpected output from get_translation (not a string)
        mock_get_translation.return_value = None

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 1: Unexpected language and translation - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Hier ist dein erstes Beispiel.(translation failed)"

def test_unexpected_language_string():
    with patch(f'{MOD}.get_language') as mock_get_language, \
         patch(f'{MOD}.get_translation') as mock_get_translation:
        # Simulate unexpected output from get_language (empty string)
        mock_get_language.return_value = ""
        # Simulate a valid translation response
        mock_get_translation.return_value = "Here is your first example."

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 2: Unexpected language string - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Here is your first example."

def test_unexpected_translation_string():
    with patch(f'{MOD}.get_language') as mock_get_language, \
         patch(f'{MOD}.get_translation') as mock_get_translation:
        # Simulate a non-English language detection
        mock_get_language.return_value = "German"
        # Simulate unexpected output from get_translation (empty string)
        mock_get_translation.return_value = ""

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 3: Unexpected translation string - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Hier ist dein erstes Beispiel.(translation failed)"

def test_exception_handling():
    with patch(f'{MOD}.get_language') as mock_get_language, \
         patch(f'{MOD}.get_translation') as mock_get_translation:
        # Simulate an exception in get_language
        mock_get_language.side_effect = Exception("Language detection failed")

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 4: Exception handling in get_language - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Hier ist dein erstes Beispiel."

        # Simulate an exception in get_translation
        mock_get_language.return_value = "German"  # Reset to a normal return
        mock_get_language.side_effect = None
        mock_get_translation.side_effect = Exception("Translation failed")

        is_eng, text = query_llm_robust("Hier ist dein erstes Beispiel.")
        print(f"Test 5: Exception handling in get_translation - is_english: {is_eng}, text: {text}")
        assert not is_eng
        assert text == "Hier ist dein erstes Beispiel."
