from dataclasses import dataclass
from datetime import datetime
from random import choice
import re

from app.rag.animal_knowledge import answer_animal_question, list_animals

WAKE_ACKNOWLEDGEMENT = "Hi! I am here. What would you like to know?"
WAKE_PHRASE = re.compile(r"^\s*hey\s+obito\b[\s,!?;:.—-]*", re.IGNORECASE)
ANIMAL_OPENERS = ("Sure! ", "Of course, ", "Good question. ")


@dataclass(frozen=True)
class AssistantReply:
    text: str
    should_exit: bool = False


def extract_wake_phrase(message: str) -> tuple[bool, str]:
    match = WAKE_PHRASE.match(message)
    if not match:
        return False, message.strip()
    return True, message[match.end() :].strip()


def respond(message: str, now: datetime | None = None) -> AssistantReply:
    has_wake_phrase, message = extract_wake_phrase(message)
    if has_wake_phrase and not message:
        return AssistantReply(WAKE_ACKNOWLEDGEMENT)

    normalized = re.sub(
        r"[^\w\s']",
        "",
        " ".join(message.casefold().strip().split()),
    )

    if normalized in {"exit", "quit", "stop", "goodbye"}:
        return AssistantReply("Goodbye.", should_exit=True)

    if re.fullmatch(r"(hi|hello|hey)( obito)?", normalized):
        return AssistantReply("Hey! I am Obito. What can I help with?")

    if normalized in {"help", "what can you do"}:
        return AssistantReply(
            "I can greet you, tell you the time or date, repeat a phrase, "
            "answer questions from my animal files, and end the session."
        )

    if normalized in {
        "what time is it",
        "tell me the time",
        "what is the time",
    }:
        current_time = now or datetime.now()
        return AssistantReply(
            f"It's {current_time.strftime('%I:%M %p').lstrip('0')} right now."
        )

    if normalized in {
        "what is the date",
        "what is today's date",
        "what day is it",
    }:
        current_time = now or datetime.now()
        return AssistantReply(f"Today is {current_time.strftime('%A, %B %d, %Y')}.")

    repeat_match = re.fullmatch(r"repeat after me[, ]+(.+)", message.strip(), re.I)
    if repeat_match:
        return AssistantReply(repeat_match.group(1).strip())

    animal_answer = answer_animal_question(message)
    if animal_answer:
        if animal_answer.startswith("Which animal") or animal_answer.startswith(
            "Please name"
        ):
            return AssistantReply(animal_answer)
        return AssistantReply(f"{choice(ANIMAL_OPENERS)}{animal_answer}")

    animals = ", ".join(list_animals())
    return AssistantReply(
        "Sorry, I do not have that in my animal notes yet. "
        f"I can tell you about {animals}. Say help if you want to hear my commands."
    )
