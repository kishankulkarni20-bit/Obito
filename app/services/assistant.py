from dataclasses import dataclass
from datetime import datetime
import re


@dataclass(frozen=True)
class AssistantReply:
    text: str
    should_exit: bool = False


def respond(message: str, now: datetime | None = None) -> AssistantReply:
    normalized = re.sub(
        r"[^\w\s']",
        "",
        " ".join(message.casefold().strip().split()),
    )

    if normalized in {"exit", "quit", "stop", "goodbye"}:
        return AssistantReply("Goodbye.", should_exit=True)

    if re.fullmatch(r"(hi|hello|hey)( obito)?", normalized):
        return AssistantReply("Hello! I am Obito. How can I help?")

    if normalized in {"help", "what can you do"}:
        return AssistantReply(
            "I can greet you, tell you the time or date, repeat a phrase, "
            "and end the session. More skills can be added."
        )

    if normalized in {
        "what time is it",
        "tell me the time",
        "what is the time",
    }:
        current_time = now or datetime.now()
        return AssistantReply(f"It is {current_time.strftime('%I:%M %p').lstrip('0')}.")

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

    return AssistantReply(
        f"I heard you say: {message.strip()}. "
        "I do not have a command for that yet. Say help to hear what I can do."
    )
