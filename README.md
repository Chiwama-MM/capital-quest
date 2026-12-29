# Capital Quest

A multi-player console quiz on world capitals, written in plain Python with a small object-oriented core.

[![tests](https://github.com/Chiwama-MM/capital-quest/actions/workflows/tests.yml/badge.svg)](https://github.com/Chiwama-MM/capital-quest/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-555?style=flat-square)
![Licence](https://img.shields.io/badge/licence-MIT-555?style=flat-square)

## Why

I wanted a small program with real rules that is easy to get subtly wrong: no repeated questions across players, ranks that stay fair when players pick different round lengths, and input handling that never crashes the game. A quiz fits that well. Each class does one job, and you can test it without a terminal.

## What it does

Players take turns answering multiple-choice questions ("What is the capital of Peru?", options A to D). Each player picks a mode and a round length:

- **Random mode** draws from all 195 countries.
- **Continent mode** narrows the pool to one of six continents, showing how many unused questions each still has.
- **Round length** is 10 or 15 questions, or a custom number from 10 up to whatever is left in the pool.

Answers are recorded silently, and the breakdown appears at the end of the round: each question, your answer, the correct capital where you missed it, and your score and percentage. Once nobody else wants to play, a final leaderboard ranks everyone and announces the winner and the average score.

## How to play

1. Run the game (see below) and read the welcome screen.
2. Enter your name. Letters, spaces, hyphens and apostrophes are allowed, and names must be unique within a session (case-insensitive).
3. Choose `1` for Random mode or `2` for Continent mode, then pick a continent if asked.
4. Choose how many questions to play.
5. Answer each question with `A`, `B`, `C` or `D` (case doesn't matter).
6. Read your results, then answer `Y` to hand over to the next player or `N` to see the leaderboard.

Press `Ctrl+C` at any point to quit. If at least one round finished, the leaderboard still prints.

## Design

The game is five classes, each with a single responsibility. `GameEngine` owns the session, and everything below it is plain data plus logic you can test.

```mermaid
classDiagram
    class GameEngine {
        question_bank
        leaderboard: dict
        used_question_ids: set
        start()
    }
    class QuestionBank {
        countries: list
        generate_questions(count, continent, exclude_ids)
    }
    class Quiz {
        run()
        show_summary()
    }
    class Player {
        name
        score
        record_answer()
        get_percentage()
    }
    class Question {
        country
        correct_answer
        options: dict
        check_answer(choice)
    }
    GameEngine --> QuestionBank : loads
    GameEngine ..> Quiz : runs one per player
    QuestionBank ..> Question : creates
    Quiz o-- Question
    Quiz --> Player : records answers
```

| Class | Responsibility |
|---|---|
| `Question` | One country, its correct capital, and a shuffled A to D option map. Knows whether a choice is correct. |
| `QuestionBank` | Loads `countries.csv`, filters by continent, excludes used countries, and builds questions with three distinct wrong capitals drawn from the rest of the dataset. |
| `Player` | Name, score and a per-question results dictionary. Calculates the percentage and prints the breakdown. |
| `Quiz` | Runs one round for one player: shows questions, validates input, and records answers without giving feedback mid-round. |
| `GameEngine` | The session loop. It handles player setup, mode and length menus, tracking used questions across players, and the leaderboard. |

A few decisions worth calling out:

- **No repeats across players.** `GameEngine` keeps a set of country IDs already asked. When fewer than 10 unused questions remain for the chosen mode, it clears that set, warns the player that repeats are now possible, and carries on rather than failing.
- **Fair ranking.** Players can choose different round lengths, so the leaderboard sorts by percentage first and raw score second. 15/15 ranks above 10/10, and only identical percentage and score share a rank (positions skip after a tie, so 1, 1, 3). The winner announcement uses the same rule, so it always matches rank 1.
- **Data-driven questions.** All questions come from the CSV. Swapping or extending the dataset needs no code change.
- **Defensive input.** Every prompt loops until it gets a valid value. A missing or empty data file exits with a clear message instead of a traceback.

## Run it

Python 3.10 or later. The game uses only the standard library.

```bash
python capital_quest.py
```

Keep `countries.csv` next to the script; the game resolves the path relative to its own file, so you can launch it from any directory. Emoji display best in a modern terminal (Windows Terminal, VS Code, macOS Terminal). On a legacy Windows console, set `PYTHONIOENCODING=utf-8` first.

To run the tests:

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the question bank (pool filtering, exclusions, distinct options), scoring, and the leaderboard rules for ties, tie-breaks and the average.

## Limitations and next steps

- Each country has exactly one capital, as listed in the CSV. Countries with split capitals (for example, administrative and legislative seats) accept only the listed city.
- Scores live in memory for one session; there is no persistent high-score table.
- Wrong options are drawn at random from all capitals, so some are easy to rule out. Drawing them from the same continent would make questions harder.
- Console I/O is mixed into the classes (`display`, `display_results`). Separating presentation would make a GUI or web front end straightforward.

## Data & credits

`countries.csv` lists 195 countries with one capital and a continent each: Africa 54, Asia 47, Europe 45, North America 23, Oceania 14, South America 12.

## Licence

MIT. See [LICENSE](LICENSE).
