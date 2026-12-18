from datetime import datetime

from app.services.assistant import extract_wake_phrase, respond


def test_greeting_is_handled_locally() -> None:
    assert respond("Hello Obito").text == "Hey! I am Obito. What can I help with?"


def test_time_command_uses_given_clock() -> None:
    current_time = datetime(2026, 12, 19, 9, 5)

    assert respond("what time is it", now=current_time).text == "It's 9:05 AM right now."


def test_repeat_command_repeats_requested_phrase() -> None:
    assert respond("repeat after me, local voice").text == "local voice"


def test_exit_command_requests_shutdown() -> None:
    result = respond("Stop.")

    assert result.text == "Goodbye."
    assert result.should_exit


def test_animal_question_uses_local_rag_notes() -> None:
    response = respond("What do elephants eat?")

    assert response.text.startswith(
        ("Sure! ", "Of course, ", "Good question. ")
    )
    assert "African elephants are herbivores" in response.text
    assert "grasses, leaves, bark" in response.text


def test_wake_phrase_is_acknowledged_politely() -> None:
    assert respond("Hey Obito").text == "Hi! I am here. What would you like to know?"


def test_wake_phrase_is_removed_before_answering_question() -> None:
    woke_up, question = extract_wake_phrase("Hey Obito, what do elephants eat?")

    assert woke_up
    assert question == "what do elephants eat?"
    response = respond(question).text
    assert "African elephants are herbivores" in response


def test_regular_speech_is_not_mistaken_for_wake_phrase() -> None:
    woke_up, message = extract_wake_phrase("What do elephants eat?")

    assert not woke_up
    assert message == "What do elephants eat?"
