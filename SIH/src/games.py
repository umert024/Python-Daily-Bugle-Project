# =============================================================================
#  src/games.py
#
#  This file contains the GAME LOGIC for the four newspaper games:
#    1. SudokuGame      – generates a valid 9×9 puzzle and its solution
#    2. WordSearchGame  – builds a grid with hidden words
#    3. ConnectionsGame – holds the category puzzles (no logic needed here)
#    4. CrosswordGame   – holds the clues and answer grid
#
#  NOTE: This file only handles DATA and LOGIC.
#        The actual tkinter widgets that draw the games live in app.py.
#
#  HOW IMPORTS WORK:
#      from src.games import SudokuGame, WordSearchGame, ConnectionsGame, CrosswordGame
# =============================================================================

import random


# =============================================================================
#  1. SUDOKU
# =============================================================================

class SudokuGame:
    """
    Generates a complete, valid 9×9 Sudoku board and then
    creates a puzzle by removing (masking) some of the numbers.

    Attributes:
        solution  – 9×9 list of lists with the FULL correct board
        puzzle    – 9×9 list of lists with some cells set to 0 (blank)
    """

    def __init__(self, blanks=40):
        """
        blanks – how many cells to hide (default 40 → medium difficulty).
        Higher = harder. Maximum useful value is about 55.
        """
        self.solution = self._generate_full_board()
        self.puzzle   = self._mask(self.solution, blanks)

    # ── Internal: generate a shuffled, valid 9×9 board ───────────────────────
    def _generate_full_board(self):
        """
        Uses a mathematical pattern to fill a valid Sudoku grid,
        then shuffles rows/columns/numbers so every puzzle looks different.
        """
        base = 3
        side = base * base   # 9

        # Pattern function: maps (row, col) → digit index
        def pattern(r, c):
            return (base * (r % base) + r // base + c) % side

        def shuffle(seq):
            return random.sample(seq, len(seq))

        # Create shuffled row and column groups
        row_base = range(base)
        rows = [g * base + r for g in shuffle(row_base) for r in shuffle(row_base)]
        cols = [g * base + c for g in shuffle(row_base) for c in shuffle(row_base)]
        nums = shuffle(range(1, side + 1))   # shuffled digits 1-9

        # Build the board using the pattern
        board = [[nums[pattern(r, c)] for c in cols] for r in rows]
        return board

    # ── Internal: hide some cells to create the puzzle ────────────────────────
    def _mask(self, board, blanks):
        """Copy the board and set 'blanks' random cells to 0."""
        puzzle = [row[:] for row in board]   # make a copy, not a reference!

        # Get all cell positions, shuffle them, take the first N
        all_cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(all_cells)

        for r, c in all_cells[:blanks]:
            puzzle[r][c] = 0   # 0 means "blank" in our puzzle

        return puzzle


# =============================================================================
#  2. WORD SEARCH
# =============================================================================

class WordSearchGame:
    """
    Builds a square grid of letters with hidden words placed in
    8 different directions (horizontal, vertical, and all diagonals).

    Attributes:
        size          – grid is size × size (default 14)
        words_to_find – list of 8 randomly chosen words from the word bank
        grid          – 2D list of uppercase letters
        placed        – list of (word, positions) tuples for answer checking
        found         – set of words the player has already found
    """

    # Word bank – news and India-themed words
    WORD_BANK = [
        "PYTHON", "INDIA", "BUGLE", "PRESS", "MEDIA",  "SPORTS",
        "TECH",   "WORLD", "DAILY", "NEWS",  "BUDGET", "BUSINESS",
        "HEALTH", "SCIENCE", "CRICKET", "CINEMA", "MARKET",
        "RUPEE",  "DELHI", "MUMBAI", "BALLOT", "SUMMIT", "TREATY",
    ]

    def __init__(self, size=14):
        self.size          = size
        self.words_to_find = random.sample(self.WORD_BANK, 8)
        self.grid, self.placed = self._build_grid()
        self.found         = set()   # words player has found so far

    # ── Internal: build the grid ───────────────────────────────────────────────
    def _build_grid(self):
        # Start with a grid full of placeholder dots
        grid = [["·"] * self.size for _ in range(self.size)]
        placed = []

        # All 8 directions: (row-step, col-step)
        directions = [
            (0,  1),   # right
            (1,  0),   # down
            (1,  1),   # diagonal down-right
            (0, -1),   # left
            (-1, 0),   # up
            (-1,-1),   # diagonal up-left
            (1, -1),   # diagonal down-left
            (-1, 1),   # diagonal up-right
        ]

        for word in self.words_to_find:
            placed_word = False

            # Try up to 200 random positions before giving up on this word
            for _ in range(200):
                dr, dc   = random.choice(directions)
                start_r  = random.randint(0, self.size - 1)
                start_c  = random.randint(0, self.size - 1)

                # Calculate all cell positions the word would occupy
                positions = [
                    (start_r + i * dr, start_c + i * dc)
                    for i in range(len(word))
                ]

                # Check if all positions are inside the grid AND either
                # empty or already contain the correct letter (overlap is OK)
                fits = all(
                    0 <= r < self.size and
                    0 <= c < self.size and
                    (grid[r][c] == "·" or grid[r][c] == word[i])
                    for i, (r, c) in enumerate(positions)
                )

                if fits:
                    # Place the word into the grid
                    for i, (r, c) in enumerate(positions):
                        grid[r][c] = word[i]
                    placed.append((word, positions))
                    placed_word = True
                    break

            if not placed_word:
                print(f"[WordSearch] Could not place '{word}' – skipping")

        # Fill remaining dots with random letters
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c] == "·":
                    grid[r][c] = random.choice(letters)

        return grid, placed


# =============================================================================
#  3. CONNECTIONS
#  (NY Times Connections-style: find 4 groups of 4 words)
# =============================================================================

class ConnectionsGame:
    """
    Holds a list of pre-made Connections puzzles.
    Each puzzle has a title and 4 categories, each with exactly 4 words.

    The actual game logic (selecting, submitting) lives in app.py
    because it involves tkinter widgets.

    Usage:
        puzzle = random.choice(ConnectionsGame.PUZZLES)
        title  = puzzle["title"]
        for category_name, words in puzzle["categories"]:
            print(category_name, words)
    """

    PUZZLES = [
        {
            "title": "Indian Media",
            "categories": [
                ("Indian Cities",    ["DELHI",   "MUMBAI",  "PUNE",    "JAIPUR"]),
                ("News Channels",    ["CNN",     "BBC",     "NDTV",    "WION"]),
                ("Newspapers",       ["TIMES",   "HINDU",   "EXPRESS", "TRIBUNE"]),
                ("Traditional Games",["CRICKET", "HOCKEY",  "KABADDI", "CHESS"]),
            ],
        },
        {
            "title": "Finance & Tech",
            "categories": [
                ("Currencies",       ["RUPEE",   "DOLLAR",  "EURO",    "YEN"]),
                ("Big Tech",         ["APPLE",   "GOOGLE",  "META",    "AMAZON"]),
                ("Stock Exchanges",  ["NYSE",    "BSE",     "NSE",     "LSE"]),
                ("Crypto coins",     ["BITCOIN", "ETHER",   "SOLANA",  "DOGE"]),
            ],
        },
        {
            "title": "World Geography",
            "categories": [
                ("G7 Countries",     ["USA",     "UK",      "JAPAN",   "CANADA"]),
                ("BRICS Nations",    ["INDIA",   "CHINA",   "RUSSIA",  "BRAZIL"]),
                ("ASEAN Members",    ["VIETNAM", "THAILAND","SINGAPORE","MYANMAR"]),
                ("Nordic Countries", ["SWEDEN",  "NORWAY",  "DENMARK", "FINLAND"]),
            ],
        },
        {
            "title": "Science & Space",
            "categories": [
                ("Planets",          ["MARS",    "VENUS",   "SATURN",  "JUPITER"]),
                ("Elements",         ["GOLD",    "IRON",    "NEON",    "ARGON"]),
                ("Scientists",       ["NEWTON",  "DARWIN",  "CURIE",   "TESLA"]),
                ("Space Agencies",   ["NASA",    "ISRO",    "ESA",     "JAXA"]),
            ],
        },
    ]


# =============================================================================
#  4. CROSSWORD
#  A simple mini crossword. The grid uses '·' for black cells.
# =============================================================================

class CrosswordGame:
    """
    Holds a static mini-crossword puzzle.
    The grid, clues, and answers are all pre-defined here.

    To add your own puzzle, edit GRID and CLUES below.
    Each entry in CLUES is a tuple: (number, clue_text, answer)
    """

    # The grid – each character is one cell.
    # '·' = black cell (blocked), any letter = white cell.
    # The letters shown here are the CORRECT answers (used for reveal).
    GRID = [
        "M·G·B·",
        "OOGLE·",
        "MBAI··",
        "B·I···",
        "NILE··",
        "I·D···",
    ]

    CLUES = {
        "ACROSS": [
            (1, "India's financial capital (6)",  "MUMBAI"),
            (5, "Famous search engine (6)",        "GOOGLE"),
            (7, "Famous river in Egypt (4)",       "NILE"),
        ],
        "DOWN": [
            (1, "Currency of India (5)",           "RUPEE"),
            (2, "Capital city of India (5)",       "DELHI"),
            (3, "Biggest ocean on Earth (7)",      "PACIFIC"),
            (4, "This newspaper's instrument (5)", "BUGLE"),
        ],
    }
