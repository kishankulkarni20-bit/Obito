from pathlib import Path

from app.rag.animal_knowledge import answer_animal_question


def test_animal_question_retrieves_matching_fact_section(tmp_path: Path) -> None:
    (tmp_path / "elephant.md").write_text(
        "# Elephant\n"
        "Aliases: elephant, elephants\n\n"
        "## Overview\n"
        "Elephants are large mammals.\n\n"
        "## Diet\n"
        "Elephants eat grasses, leaves, and bark.\n",
        encoding="utf-8",
    )

    answer = answer_animal_question("What do elephants eat?", tmp_path)

    assert answer == "Elephant. Diet: Elephants eat grasses, leaves, and bark."


def test_animal_question_retrieves_overview(tmp_path: Path) -> None:
    (tmp_path / "lion.md").write_text(
        "# Lion\n"
        "Aliases: lion, lions\n\n"
        "## Overview\n"
        "Lions are large cats.\n",
        encoding="utf-8",
    )

    answer = answer_animal_question("Tell me about a lion.", tmp_path)

    assert answer == "Lion. Overview: Lions are large cats."


def test_unknown_animal_returns_no_answer(tmp_path: Path) -> None:
    (tmp_path / "lion.md").write_text(
        "# Lion\nAliases: lion\n\n## Overview\nLions are cats.\n",
        encoding="utf-8",
    )

    assert answer_animal_question("Tell me about a shark.", tmp_path) is None


def test_unknown_animal_is_not_mistaken_for_a_similar_fact(
    tmp_path: Path,
) -> None:
    (tmp_path / "elephant.md").write_text(
        "# Elephant\n"
        "Aliases: elephant, elephants\n\n"
        "## Diet\n"
        "Elephants eat grasses and leaves.\n",
        encoding="utf-8",
    )

    assert answer_animal_question("What do sharks eat?", tmp_path) is None


def test_question_without_animal_name_uses_vector_similarity(
    tmp_path: Path,
) -> None:
    (tmp_path / "cheetah.md").write_text(
        "# Cheetah\n"
        "Aliases: cheetah, cheetahs\n\n"
        "## Overview\n"
        "The cheetah is the fastest land animal.\n\n"
        "## Speed\n"
        "Cheetahs can run at high speed for short bursts.\n",
        encoding="utf-8",
    )
    (tmp_path / "tiger.md").write_text(
        "# Tiger\n"
        "Aliases: tiger, tigers\n\n"
        "## Overview\n"
        "Tigers are large cats with striped coats.\n\n"
        "## Habitat\n"
        "Wild tigers live in parts of Asia.\n",
        encoding="utf-8",
    )

    answer = answer_animal_question("Which animal is the fastest on land?", tmp_path)

    assert answer is not None
    assert answer.startswith("Cheetah.")
