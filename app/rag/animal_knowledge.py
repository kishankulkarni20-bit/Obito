from collections import Counter
from dataclasses import dataclass
import math
from pathlib import Path
import re


ANIMAL_KNOWLEDGE_DIR = (
    Path(__file__).resolve().parents[2] / "knowledge" / "animals"
)
STOP_WORDS = {
    "a",
    "about",
    "an",
    "and",
    "are",
    "can",
    "do",
    "does",
    "for",
    "how",
    "i",
    "in",
    "is",
    "it",
    "me",
    "of",
    "on",
    "tell",
    "the",
    "they",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "you",
}
TOPIC_TERMS = {
    "habitat": {"where", "habitat", "live", "lives", "found", "home"},
    "diet": {"eat", "eats", "food", "diet", "feed", "feeds"},
    "size": {"size", "large", "largest", "big", "tall", "height", "weight", "weigh"},
    "lifespan": {"lifespan", "old", "age", "year", "years", "long"},
    "behavior": {
        "behavior",
        "social",
        "group",
        "communicate",
        "smart",
        "intelligent",
    },
    "speed": {"fast", "fastest", "speed", "quick", "run", "running"},
}


@dataclass(frozen=True)
class AnimalDocument:
    name: str
    aliases: tuple[str, ...]
    sections: dict[str, str]


@dataclass(frozen=True)
class FactChunk:
    animal: str
    topic: str
    text: str


def _normalize(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s'-]", " ", text.casefold()).split())


def _terms(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.casefold())
    normalized = []
    for word in words:
        if word in STOP_WORDS:
            continue
        if len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"
        elif len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        normalized.append(word)
    return normalized


def _load_documents(knowledge_dir: Path) -> list[AnimalDocument]:
    if not knowledge_dir.is_dir():
        raise FileNotFoundError(f"Animal knowledge folder not found: {knowledge_dir}")

    documents = []
    for path in sorted(knowledge_dir.glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        name = ""
        aliases: tuple[str, ...] = ()
        sections: dict[str, str] = {}
        current_section: str | None = None
        current_lines: list[str] = []

        def save_section() -> None:
            if current_section and current_lines:
                sections[current_section] = " ".join(current_lines).strip()

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("# "):
                name = stripped[2:].strip()
            elif stripped.casefold().startswith("aliases:"):
                aliases = tuple(
                    alias.strip()
                    for alias in stripped.partition(":")[2].split(",")
                    if alias.strip()
                )
            elif stripped.startswith("## "):
                save_section()
                current_section = stripped[3:].strip().casefold()
                current_lines = []
            elif stripped:
                current_lines.append(stripped)
            elif current_lines:
                current_lines.append(" ")

        save_section()
        if not name:
            name = path.stem.replace("_", " ").title()
        if not aliases:
            aliases = (name,)
        documents.append(AnimalDocument(name, aliases, sections))

    if not documents:
        raise FileNotFoundError(f"No animal information files found in {knowledge_dir}")
    return documents


def _fact_chunks(documents: list[AnimalDocument]) -> list[FactChunk]:
    return [
        FactChunk(document.name, topic, text)
        for document in documents
        for topic, text in document.sections.items()
    ]


def _tfidf_vectors(chunks: list[FactChunk]) -> list[dict[str, float]]:
    token_lists = [
        _terms(f"{chunk.animal} {chunk.topic} {chunk.text}")
        for chunk in chunks
    ]
    document_frequency = Counter(
        term for tokens in token_lists for term in set(tokens)
    )
    document_count = len(token_lists)
    vectors = []

    for tokens in token_lists:
        counts = Counter(tokens)
        vectors.append(
            {
                term: (1 + math.log(count))
                * (1 + math.log(document_count / document_frequency[term]))
                for term, count in counts.items()
            }
        )
    return vectors


def _cosine_similarity(
    query_terms: list[str],
    chunk_vector: dict[str, float],
    document_count: int,
    document_frequency: Counter[str],
) -> float:
    counts = Counter(query_terms)
    query_vector = {
        term: (1 + math.log(count))
        * (1 + math.log(document_count / document_frequency[term]))
        for term, count in counts.items()
        if term in document_frequency
    }
    query_length = math.sqrt(sum(value * value for value in query_vector.values()))
    chunk_length = math.sqrt(sum(value * value for value in chunk_vector.values()))
    if not query_length or not chunk_length:
        return 0.0
    dot_product = sum(
        value * chunk_vector.get(term, 0.0)
        for term, value in query_vector.items()
    )
    return dot_product / (query_length * chunk_length)


def answer_animal_question(
    question: str,
    knowledge_dir: Path = ANIMAL_KNOWLEDGE_DIR,
) -> str | None:
    documents = _load_documents(knowledge_dir)
    chunks = _fact_chunks(documents)
    if not chunks:
        return None

    normalized_question = _normalize(question)
    padded_question = f" {normalized_question} "
    alias_matches = [
        (len(_normalize(alias).split()), document)
        for document in documents
        for alias in document.aliases
        if f" {_normalize(alias)} " in padded_question
    ]

    if alias_matches:
        longest_alias = max(length for length, _ in alias_matches)
        matching_documents = {
            document.name
            for length, document in alias_matches
            if length == longest_alias
        }
        if len(matching_documents) != 1:
            return "Which animal do you mean?"
        animal = matching_documents.pop()
        candidate_chunks = [chunk for chunk in chunks if chunk.animal == animal]
        query_words = set(normalized_question.split())
        topics = (
            ["lifespan"]
            if "how long" in normalized_question
            else [
                topic
                for topic, terms in TOPIC_TERMS.items()
                if query_words.intersection(terms)
            ]
        )
        if topics:
            topic_chunks = [
                chunk for chunk in candidate_chunks if chunk.topic in topics
            ]
            if topic_chunks:
                candidate_chunks = topic_chunks
        else:
            overview_chunks = [
                chunk for chunk in candidate_chunks if chunk.topic == "overview"
            ]
            if overview_chunks:
                candidate_chunks = overview_chunks
    else:
        candidate_chunks = chunks

    if not candidate_chunks:
        return None

    all_terms = [_terms(f"{chunk.animal} {chunk.topic} {chunk.text}") for chunk in chunks]
    document_frequency = Counter(
        term for terms in all_terms for term in set(terms)
    )
    query_terms = _terms(question)
    distinct_query_terms = set(query_terms)
    if not distinct_query_terms:
        return None
    coverage = len(distinct_query_terms.intersection(document_frequency)) / len(
        distinct_query_terms
    )
    if not alias_matches and coverage < 0.6:
        return None

    scored_chunks = [
        (
            _cosine_similarity(
                query_terms,
                vector,
                len(chunks),
                document_frequency,
            ),
            chunk,
        )
        for chunk, vector in zip(chunks, _tfidf_vectors(chunks))
        if chunk in candidate_chunks
    ]
    scored_chunks.sort(key=lambda result: result[0], reverse=True)

    best_score, best_chunk = scored_chunks[0]
    if best_score == 0:
        return None
    if len(scored_chunks) > 1:
        next_score, next_chunk = scored_chunks[1]
        if (
            not alias_matches
            and best_chunk.animal != next_chunk.animal
            and math.isclose(best_score, next_score, rel_tol=1e-9)
        ):
            return "Please name the animal so I can find the right information."

    return f"{best_chunk.animal}. {best_chunk.topic.title()}: {best_chunk.text}"


def list_animals(knowledge_dir: Path = ANIMAL_KNOWLEDGE_DIR) -> tuple[str, ...]:
    return tuple(document.name for document in _load_documents(knowledge_dir))
