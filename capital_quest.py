"""
Capital Quest - A Multi-User Console Quiz Game 🌍

Author: Chiwama Michael Mwela
Date: February 2026

Description:
    A console-based multiple-choice quiz game that tests players' knowledge
    of world capital cities. Supports multiple players, random and continent-based
    game modes, variable question counts, and a post-game leaderboard.

Data Source:
    countries.csv - Contains 195 countries with their capitals and continents.
"""

import csv
import random
import os


class Question:
    """Represents a single multiple-choice quiz question.

    Each question asks the player to identify the capital city of a given
    country, presenting four options labelled A through D.

    Attributes:
        country_id (str): The unique identifier from the dataset.
        country (str): The country name for this question.
        correct_answer (str): The correct capital city.
        options (dict): A dictionary mapping 'A','B','C','D' to capital cities.
    """

    def __init__(self, country_id, country, correct_answer, options):
        """Initialise a Question with country details and options.

        Args:
            country_id (str): The unique ID for this country in the dataset.
            country (str): The country being asked about.
            correct_answer (str): The correct capital city.
            options (dict): Dict mapping 'A','B','C','D' to capital choices.
        """
        self.country_id = country_id
        self.country = country
        self.correct_answer = correct_answer
        self.options = options

    def display(self, question_number, total_questions):
        """Display the question and its multiple-choice options.

        Args:
            question_number (int): The current question number (1-based).
            total_questions (int): The total number of questions in the round.
        """
        print(f"\n  📌 Q{question_number}/{total_questions}: "
              f"What is the capital of {self.country}?")
        print()
        for letter, capital in self.options.items():
            print(f"    {letter}) {capital}")
        print()

    def check_answer(self, user_choice):
        """Check whether the player's chosen option is correct.

        Args:
            user_choice (str): The letter chosen by the player ('A','B','C','D').

        Returns:
            bool: True if the selected option matches the correct answer.
        """
        selected_capital = self.options.get(user_choice.upper())
        return selected_capital == self.correct_answer


class QuestionBank:
    """Loads country data from CSV and generates quiz questions.

    Handles reading the dataset, filtering by continent, selecting random
    countries, and constructing Question objects with plausible wrong options.

    Attributes:
        countries (list): List of dicts with keys: country_id, country, capital, continent.
        all_capitals (list): List of all capital city names for generating wrong options.
    """

    def __init__(self, filepath):
        """Initialise the QuestionBank by loading data from a CSV file.

        Args:
            filepath (str): Path to the countries CSV file.
        """
        self.countries = []
        self.all_capitals = []
        self._load_data(filepath)

    def _load_data(self, filepath):
        """Read the CSV file and populate the countries list.

        Args:
            filepath (str): Path to the countries CSV file.

        Raises:
            SystemExit: Exits the program if the file is missing or empty.
        """
        try:
            with open(filepath, mode="r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    self.countries.append(row)
                    self.all_capitals.append(row["capital"])
        except FileNotFoundError:
            print("  ❌ Error: Game data file not found. "
                  "Please ensure the data file is present.")
            raise SystemExit(1)

        if not self.countries:
            print("  ❌ Error: Game data file is empty. Cannot start the game.")
            raise SystemExit(1)

    def get_available_continents(self):
        """Return a sorted list of unique continent names from the dataset.

        Returns:
            list: Sorted list of continent name strings.
        """
        continents = set()
        for country in self.countries:
            continents.add(country["continent"])
        return sorted(continents)

    def get_countries_by_continent(self, continent):
        """Filter countries belonging to a specific continent.

        Args:
            continent (str): The continent name to filter by.

        Returns:
            list: List of country dicts matching the given continent.
        """
        return [c for c in self.countries if c["continent"] == continent]

    def generate_questions(self, count, continent=None, exclude_ids=None):
        """Generate a list of Question objects for a quiz round.

        Selects random countries (optionally filtered by continent),
        excluding any country IDs already used by previous players, then
        builds multiple-choice options for each.

        Args:
            count (int): Number of questions to generate.
            continent (str or None): If provided, only use countries from this continent.
            exclude_ids (set or None): Set of country_id strings to exclude.

        Returns:
            list: A list of Question objects in random order.
        """
        # Determine the pool of countries to draw from
        if continent:
            pool = self.get_countries_by_continent(continent)
        else:
            pool = self.countries

        # Filter out questions already asked to previous players
        if exclude_ids:
            pool = [c for c in pool if c["country_id"] not in exclude_ids]

        # Ensure there are enough countries to choose from. If not enough questions but number selected, raise error.
        if count > len(pool):
            raise ValueError(f"Not enough questions available: requested {count}, available {len(pool)}")
        
        # Select random countries for the questions
        selected = random.sample(pool, count)

        questions = []
        for entry in selected:
            options = self._generate_options(entry["capital"])
            question = Question(
                country_id=entry["country_id"],
                country=entry["country"],
                correct_answer=entry["capital"],
                options=options
            )
            questions.append(question)

        return questions

    def _generate_options(self, correct_capital):
        """Create an A/B/C/D option dict with one correct and three wrong capitals.

        Wrong options are randomly selected from all capitals in the dataset,
        ensuring no duplicates and excluding the correct answer.

        Args:
            correct_capital (str): The correct capital to include.

        Returns:
            dict: Mapping of 'A','B','C','D' to capital city strings.
        """
        wrong_choices = [c for c in self.all_capitals if c != correct_capital]
        wrong_three = random.sample(wrong_choices, 3)

        # Combine correct + wrong, shuffle, assign labels
        all_four = [correct_capital] + wrong_three
        random.shuffle(all_four)

        labels = ["A", "B", "C", "D"]
        options = {}
        for i, label in enumerate(labels):
            options[label] = all_four[i]

        return options


class Player:
    """Represents a quiz player and stores their round performance.

    Tracks the player's name, score, and a detailed results dictionary
    that records their answer for each question.

    Attributes:
        name (str): The player's name.
        score (int): Number of correct answers.
        total_questions (int): Total questions in the round.
        results (dict): Dynamic dictionary tracking per-question performance.
    """

    def __init__(self, name, total_questions):
        """Initialise a Player with their name and expected question count.

        Args:
            name (str): The player's display name.
            total_questions (int): Number of questions in this round.
        """
        self.name = name
        self.score = 0
        self.total_questions = total_questions
        self.results = {}

    def record_answer(self, question_number, country, user_answer, correct_answer, is_correct):
        """Record the player's answer for a single question.

        Adds an entry to the results dictionary and increments the score
        if the answer is correct.

        Args:
            question_number (int): The question number (1-based).
            country (str): The country that was asked about.
            user_answer (str): The capital the player selected.
            correct_answer (str): The actual correct capital.
            is_correct (bool): Whether the player's answer was correct.
        """
        self.results[question_number] = {
            "country": country,
            "your_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct
        }
        if is_correct:
            self.score += 1

    def get_percentage(self):
        """Calculate the player's score as a percentage.

        Returns:
            float: The percentage score rounded to one decimal place.
        """
        return round((self.score / self.total_questions) * 100, 1)

    def display_results(self):
        """Print the full results breakdown after a round completes.

        Shows each question with the player's answer, whether it was
        correct or incorrect, and the right answer for any wrong responses.
        Finally prints the total score and percentage.
        """
        print("\n" + "=" * 58)
        print(f"  📊 Results for {self.name}")
        print("=" * 58)

        for q_num, result in self.results.items():
            if result["is_correct"]:
                print(f"  Q{q_num}: {result['country']} — "
                      f"{result['your_answer']} ✅")
            else:
                print(f"  Q{q_num}: {result['country']} — "
                      f"{result['your_answer']} ❌ "
                      f"(Correct: {result['correct_answer']})")

        print("-" * 58)
        percentage = self.get_percentage()

        # Choose a reaction emoji based on performance
        if percentage >= 80:
            reaction = "🌟 Amazing!"
        elif percentage >= 50:
            reaction = "👍 Not bad!"
        else:
            reaction = "📚 Keep learning!"

        print(f"  🏁 Score: {self.score}/{self.total_questions}")
        print(f"  📈 Percentage: {percentage}%")
        print(f"  {reaction}")
        print("=" * 58)


class Quiz:
    """Manages the execution of a single quiz round for one player.

    Iterates through the questions, collects validated input, and
    silently records answers. No feedback is given until the round ends.

    Attributes:
        questions (list): List of Question objects for this round.
        player (Player): The player taking this round.
    """

    def __init__(self, questions, player):
        """Initialise a Quiz with questions and the player.

        Args:
            questions (list): List of Question objects.
            player (Player): The Player object for this round.
        """
        self.questions = questions
        self.player = player

    def run(self):
        """Execute the quiz round, asking all questions sequentially.

        For each question, displays it, collects a validated A/B/C/D
        answer, and silently records the result. No score or correctness
        feedback is shown during the round.
        """
        total = len(self.questions)
        print(f"\n  🎮 Starting round for {self.player.name}! Good luck! 🍀\n")

        for i, question in enumerate(self.questions, start=1):
            question.display(i, total)
            user_choice = self._get_valid_answer()

            selected_capital = question.options[user_choice]
            is_correct = question.check_answer(user_choice)

            # Silently record — no feedback during the round
            self.player.record_answer(
                question_number=i,
                country=question.country,
                user_answer=selected_capital,
                correct_answer=question.correct_answer,
                is_correct=is_correct
            )

        print("\n  ⏱️  Round complete! Let's see how you did...")

    def _get_valid_answer(self):
        """Prompt the player until they enter a valid option (A, B, C, or D).

        Returns:
            str: The validated answer in uppercase ('A', 'B', 'C', or 'D').
        """
        valid_choices = {"A", "B", "C", "D"}
        while True:
            answer = input("  👉 Your answer (A/B/C/D): ").strip().upper()
            if answer in valid_choices:
                return answer
            print("  ⚠️  Invalid input. Please enter A, B, C, or D.")

    def show_summary(self):
        """Display the full round results after all questions are answered."""
        self.player.display_results()


class GameEngine:
    """Top-level orchestrator for the Capital Quest game.

    Manages the game loop: welcoming players, configuring rounds,
    running quizzes, tracking used questions, and displaying the
    final leaderboard.

    Attributes:
        question_bank (QuestionBank): The loaded question data.
        leaderboard (dict): Dynamic dictionary mapping player names to their
                            score details, built as each player completes a round.
        used_question_ids (set): Tracks country_id values already asked to
                                 previous players to avoid repetition.
    """

    def __init__(self):
        """Initialise the GameEngine by loading the question bank.

        Determines the CSV file path relative to this script's location
        so the game works regardless of the working directory.
        """
        script_dir = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(script_dir, "countries.csv")

        self.question_bank = QuestionBank(csv_path)
        self.leaderboard = {}
        self.used_question_ids = set()

    def start(self):
        """Launch the game: show welcome, run player rounds, show leaderboard.

        This is the main entry point that controls the full game lifecycle.
        Handles graceful exit if the player presses Ctrl+C at any point.
        """
        self._show_welcome()

        try:
            while True:
                self._play_round()
                if not self._ask_another_player():
                    break
        except KeyboardInterrupt:
            # Graceful exit when player presses Ctrl+C
            print("\n\n  🛑 Game interrupted by player.")
            if self.leaderboard:
                print("  📊 Showing results for completed rounds...\n")

        # Show leaderboard if at least one player completed a round
        if self.leaderboard:
            self._show_leaderboard()
        else:
            print("\n  👋 No rounds were completed. See you next time!")
            print("=" * 58)

    def _show_welcome(self):
        """Display the welcome banner and game instructions."""
        print("\n" + "=" * 58)
        print("        🌍 *** CAPITAL QUEST *** 🌍")
        print("       Test Your World Capital Knowledge!")
        print("=" * 58)
        print()
        print("  👋 Welcome to Capital Quest!")
        print()
        print("  📖 How it works:")
        print("  • You will be asked to identify capital cities")
        print("    of countries around the world.")
        print("  • Each question has 4 options: A, B, C, and D.")
        print("  • Choose the correct capital to score a point.")
        print("  • Your results will be revealed after the round.")
        print()
        print("  🎯 Game Modes:")
        print("  • Random Mode — Questions from all over the world.")
        print("  • Continent Mode — Focus on a specific continent.")
        print()
        print("  👥 Multiple players can take turns. A leaderboard")
        print("     will be shown once everyone has played.")
        print()
        print("  ⌨️  Press Ctrl+C at any time to exit the game.")
        print("     (If any rounds were completed, the leaderboard")
        print("      will still be displayed before exiting.)")
        print("=" * 58)

    def _play_round(self):
        """Run a complete round for one player.

        Collects the player's name, game mode preference, question count,
        generates questions (excluding previously used ones), runs the quiz,
        then adds the player to the leaderboard dictionary.
        """
        # Step 1: Get player name
        name = self._get_player_name()

        # Step 2: Get game mode (random or continent)
        continent = self._get_game_mode()

        # Step 3: Determine available pool excluding used questions
        if continent:
            full_pool = self.question_bank.get_countries_by_continent(continent)
        else:
            full_pool = self.question_bank.countries

        available_pool = [c for c in full_pool
                  if c["country_id"] not in self.used_question_ids]

        available = len(available_pool)

        # If there are fewer unused questions remaining than the player requested, reset the used_question_ids pool so the game can continue without crashing (repeats may occur after reset).
        if available < 10:
            print("\n  🔄 Not enough fresh questions remaining! Resetting the question pool.")
            print("  ❗ You may see repeated questions from previous rounds.\n")

            # Reset the used question IDs to allow repeats, but keep track of how many were available before reset for accurate messaging.
            self.used_question_ids.clear()
            available_pool = list(full_pool)
            available = len(available_pool) 

        # Step 4: Get desired number of questions (based on availability)
        count = self._get_question_count(available)

        # Step 5: Generate questions, excluding previously used IDs
        questions = self.question_bank.generate_questions(
            count, continent, self.used_question_ids
        )
        # Step 6: Create the player and quiz, then run
        player = Player(name, count)
        quiz = Quiz(questions, player)
        quiz.run()
        quiz.show_summary()

        # Step 7: Track the questions used in this round
        for question in questions:
            self.used_question_ids.add(question.country_id)

        # Step 8: Add player to the leaderboard dictionary
        self.leaderboard[name] = {
            "score": player.score,
            "total": player.total_questions,
            "percentage": player.get_percentage()
        }

    def _get_player_name(self):
        """Prompt for and validate the player's name.

        Ensures the name is non-empty, contains only letters, spaces,
        hyphens, and apostrophes, and has not already been used by
        another player in this game session.

        Returns:
            str: A valid, unique player name.
        """
        while True:
            name = input("\n  🙋 Enter your name: ").strip()

            # Check for empty input
            if not name:
                print("  ⚠️  Name cannot be empty. Please enter your name.")
                continue

            # Check for valid characters (letters, spaces, hyphens, apostrophes)
            if not all(c.isalpha() or c in " -'" for c in name):
                print("  ⚠️  Name can only contain letters, spaces, hyphens, and apostrophes.")
                continue

            # Check for duplicate names (case-insensitive comparison)
            if any(name.lower() == existing.lower() for existing in self.leaderboard):
                print(f"  ⚠️  '{name}' has already played. Please enter a different name.")
                continue

            return name

    def _get_game_mode(self):
        """Ask the player to choose between Random and Continent mode.

        Returns:
            str or None: The continent name if continent mode, None if random.
        """
        print("\n  🎯 Choose your game mode:")
        print("    1) 🌐 Random Mode — Questions from all continents")
        print("    2) 🗺️  Continent Mode — Focus on one continent")

        while True:
            choice = input("  Enter 1 or 2: ").strip()
            if choice == "1":
                return None
            elif choice == "2":
                return self._get_continent_choice()
            else:
                print("  ⚠️  Invalid input. Please enter 1 or 2.")

    def _get_continent_choice(self):
        """Display available continents and let the player pick one.

        Shows the number of remaining (unused) questions per continent
        to help the player make an informed choice.

        Returns:
            str: The selected continent name.
        """
        continents = self.question_bank.get_available_continents()

        print("\n  🗺️  Available continents:")
        for i, continent in enumerate(continents, start=1):
            total = len(self.question_bank.get_countries_by_continent(continent))
            remaining = len([
                c for c in self.question_bank.get_countries_by_continent(continent)
                if c["country_id"] not in self.used_question_ids
            ])
            print(f"    {i}) {continent} ({remaining}/{total} questions remaining)")

        while True:
            choice = input(f"  Enter a number (1-{len(continents)}): ").strip()
            try:
                index = int(choice) - 1
                if 0 <= index < len(continents):
                    selected = continents[index]
                    print(f"  ✅ Selected: {selected}")
                    return selected
                else:
                    print(f"  ⚠️  Please enter a number between 1 and {len(continents)}.")
            except ValueError:
                print("  ⚠️  Invalid input. Please enter a number.")

    def _get_question_count(self, max_available):
        """Ask the player to choose a question count from preset or custom options.

        Presents a menu with 10-question mode, 15-question mode, and a
        custom option. Options are only shown if the available pool supports
        them. The minimum game size is always 10 questions.

        Args:
            max_available (int): Maximum number of questions possible for
                                 the selected game mode.

        Returns:
            int: The validated number of questions.
        """
        print("\n  🔢 Choose number of questions:")
        print("    1) 📋 10 questions")

        # Only show 15-question mode if enough questions are available
        if max_available >= 15:
            print("    2) 📋 15 questions")

        # Only show custom mode if more than 15 questions are available
        if max_available > 15:
            print(f"    3) ✏️  Custom (choose between 10 and {max_available})")

        while True:
            choice = input("  Enter your choice: ").strip()

            if choice == "1":
                print("  ✅ Playing with 10 questions.")
                return 10

            elif choice == "2" and max_available >= 15:
                print("  ✅ Playing with 15 questions.")
                return 15

            elif choice == "3" and max_available > 15:
                return self._get_custom_question_count(max_available)

            else:
                # Build a dynamic valid options hint
                valid = "1"
                if max_available >= 15:
                    valid += ", 2"
                if max_available > 15:
                    valid += ", or 3"
                print(f"  ⚠️  Invalid input. Please enter {valid}.")

    def _get_custom_question_count(self, max_available):
        """Prompt the player for a custom question count between 10 and max.

        Args:
            max_available (int): The upper limit for question count.

        Returns:
            int: The validated custom question count.
        """
        while True:
            choice = input(f"  ✏️  Enter a number (10-{max_available}): ").strip()
            try:
                count = int(choice)
                if 10 <= count <= max_available:
                    print(f"  ✅ Playing with {count} questions.")
                    return count
                else:
                    print(f"  ⚠️  Please enter a number between 10 and {max_available}.")
            except ValueError:
                print("  ⚠️  Invalid input. Please enter a number.")

    def _ask_another_player(self):
        """Ask whether another player wants to take the quiz.

        Returns:
            bool: True if another player wants to play, False otherwise.
        """
        while True:
            answer = input("\n  👥 Would another player like to play? (Y/N): ").strip().upper()
            if answer == "Y":
                return True
            elif answer == "N":
                return False
            else:
                print("  ⚠️  Invalid input. Please enter Y or N.")

    def _show_leaderboard(self):
        """Display the final leaderboard after all players have finished.

        Shows all players sorted by percentage descending (fairer across
        different question counts), then by score as a tiebreaker.
        Players with identical scores and percentages share the same rank.
        Announces the winner(s) and displays the average score.
        """
        print("\n" + "=" * 58)
        print("        🏆 *** FINAL LEADERBOARD *** 🏆")
        print("=" * 58)

        # Calculate total players early — needed for winner logic and average
        total_players = len(self.leaderboard)

        # Sort by percentage descending first (fairer across different
        # question counts), then by raw score as a secondary tiebreaker
        sorted_players = sorted(
            self.leaderboard.items(),
            key=lambda item: (item[1]["percentage"], item[1]["score"]),
            reverse=True
        )

        # Rank emojis for the top 3 ranks
        rank_emojis = {1: "🥇", 2: "🥈", 3: "🥉"}

        # Assign ranks accounting for ties — players with the same
        # percentage and score share the same rank position
        current_rank = 1
        for i, (name, data) in enumerate(sorted_players):
            if i > 0:
                prev_data = sorted_players[i - 1][1]
                # Only increment rank if this player's scores differ
                # from the previous player's scores
                if (data["percentage"] != prev_data["percentage"] or
                        data["score"] != prev_data["score"]):
                    current_rank = i + 1

            emoji = rank_emojis.get(current_rank, "  ")
            print(f"  {emoji} {current_rank}. {name} — "
                  f"{data['score']}/{data['total']} "
                  f"({data['percentage']}%)")

        # Determine winner(s) — collect all players sharing the top
        # percentage (primary sort key that determines rank 1)
        top_percentage = sorted_players[0][1]["percentage"]
        top_score = sorted_players[0][1]["score"]
        winners = [
            name for name, data in sorted_players
            if data["percentage"] == top_percentage and data["score"] == top_score
        ]

        # Announce results based on number of players and ties
        print()
        if total_players == 1:
            # Single player — no competition to announce
            print(f"  🎉 Well played, {sorted_players[0][0]}!")
        elif len(winners) == 1:
            winner_data = sorted_players[0][1]
            print(f"  🎉 Winner: {winners[0]} with "
                  f"{winner_data['score']}/{winner_data['total']} "
                  f"({winner_data['percentage']}%)!")
        else:
            print(f"  🎉 It's a tie! Winners: {', '.join(winners)}")
            print(f"     Each scored {top_percentage}%!")

        # Calculate and display average score across all players
        total_scores = sum(data["score"] for _, data in self.leaderboard.items())
        average = round(total_scores / total_players, 1)
        print(f"  📊 Average score across all players: {average}")

        print("\n  👋 Thank you for playing Capital Quest! See you next time!")
        print("=" * 58)


# ============================================================
# Entry point — starts the game when the script is run directly
# ============================================================
if __name__ == "__main__":
    try:
        game = GameEngine()
        game.start()
    except KeyboardInterrupt:
        # Final safety net for Ctrl+C during initialisation
        print("\n\n  🛑 Game exited. Goodbye! 👋")