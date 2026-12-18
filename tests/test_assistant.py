from datetime import datetime

from app.services.assistant import respond


def test_greeting_is_handled_locally() -> None:
    assert respond("Hello Obito").text == "Hello! I am Obito. How can I help?"


def test_time_command_uses_given_clock() -> None:
    current_time = datetime(2026, 12, 19, 9, 5)

    assert respond("what time is it", now=current_time).text == "It is 9:05 AM."


def test_repeat_command_repeats_requested_phrase() -> None:
    assert respond("repeat after me, local voice").text == "local voice"


def test_exit_command_requests_shutdown() -> None:
    result = respond("Stop.")

    assert result.text == "Goodbye."
    assert result.should_exit


def test_animal_question_uses_local_rag_notes() -> None:
    response = respond("What do elephants eat?")

    assert response.text.startswith("African elephant. Diet:")
    assert "grasses, leaves, bark" in response.text
