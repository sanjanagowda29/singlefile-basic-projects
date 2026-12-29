"""Minesweeper game played in the terminal."""

import random


BOARD_SIZE = 8
MINE_COUNT = 10


def create_board(size=BOARD_SIZE):
    """Create a blank board of hidden cells."""
    return [["#" for _ in range(size)] for _ in range(size)]


def place_mines(size=BOARD_SIZE, mine_count=MINE_COUNT, rng=None):
    """Place mines at unique random coordinates."""
    rng = rng or random
    positions = list((row, col) for row in range(size) for col in range(size))
    return set(rng.sample(positions, mine_count))


def count_adjacent(row, col, mines, size=BOARD_SIZE):
    """Count mines adjacent to a board position."""
    count = 0
    for row_offset in (-1, 0, 1):
        for col_offset in (-1, 0, 1):
            neighbor = (row + row_offset, col + col_offset)
            if neighbor != (row, col) and 0 <= neighbor[0] < size and 0 <= neighbor[1] < size:
                if neighbor in mines:
                    count += 1
    return count


def reveal_area(row, col, mines, revealed, size=BOARD_SIZE):
    """Reveal empty areas and their numbered borders."""
    if revealed[row][col]:
        return

    revealed[row][col] = True
    if count_adjacent(row, col, mines, size) != 0:
        return

    for row_offset in (-1, 0, 1):
        for col_offset in (-1, 0, 1):
            next_row = row + row_offset
            next_col = col + col_offset
            if (0 <= next_row < size and 0 <= next_col < size
                    and (next_row, next_col) not in mines
                    and not revealed[next_row][next_col]):
                reveal_area(next_row, next_col, mines, revealed, size)


def display_board(revealed, mines, size=BOARD_SIZE, flagged=None, output_func=print):
    """Display the board using hidden, revealed, flagged, and mine symbols."""
    flagged = flagged or set()
    output_func("\n    " + " ".join(str(col + 1).rjust(2) for col in range(size)))

    for row in range(size):
        cells = []
        for col in range(size):
            position = (row, col)
            if position in flagged:
                symbol = "F"
            elif not revealed[row][col]:
                symbol = "#"
            elif position in mines:
                symbol = "*"
            else:
                adjacent = count_adjacent(row, col, mines, size)
                symbol = " " if adjacent == 0 else str(adjacent)
            cells.append(symbol.rjust(2))
        output_func(str(row + 1).rjust(3) + " " + " ".join(cells))
    output_func("")


def parse_coordinate(raw_coordinate, size=BOARD_SIZE):
    """Parse a row and column entered in 'row column' format."""
    try:
        row_text, col_text = raw_coordinate.strip().split()
        row = int(row_text) - 1
        col = int(col_text) - 1
    except (AttributeError, ValueError):
        return None

    if not (0 <= row < size and 0 <= col < size):
        return None
    return row, col


def run_game(seed=None, input_func=input, output_func=print):
    """Run one Minesweeper game and return whether the player won."""
    rng = random.Random(seed)
    mines = place_mines(rng=rng)
    revealed = [[False for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    flagged = set()

    output_func("\n=== Minesweeper ===")
    output_func("Find all safe cells. Type 'f row column' to flag a cell.")
    output_func("Type 'row column' to reveal a cell, or 'quit' to stop.")

    while True:
        display_board(revealed, mines, flagged=flagged, output_func=output_func)

        safe_cells = BOARD_SIZE * BOARD_SIZE - MINE_COUNT
        revealed_safe_cells = sum(
            revealed[row][col]
            and (row, col) not in mines
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
        )

        if revealed_safe_cells == safe_cells:
            output_func("You cleared the board! You win!")
            return True

        raw_choice = input_func("\nEnter a move: ").strip()
        if raw_choice.lower() == "quit":
            output_func("Thanks for playing!")
            return False

        parts = raw_choice.lower().split()
        is_flag = len(parts) == 3 and parts[0] == "f"
        coordinate_text = " ".join(parts[1:] if is_flag else parts)
        coordinate = parse_coordinate(coordinate_text)

        if coordinate is None:
            output_func("Enter 'row column', 'f row column', or 'quit'.")
            continue

        row, col = coordinate
        position = (row, col)

        if is_flag:
            if revealed[row][col]:
                output_func("That cell is already revealed.")
            elif position in flagged:
                flagged.remove(position)
                output_func("Flag removed.")
            else:
                flagged.add(position)
                output_func("Cell flagged.")
            continue

        if position in flagged:
            output_func("That cell is flagged. Remove the flag before revealing it.")
            continue

        if position in mines:
            revealed[row][col] = True
            display_board(revealed, mines, flagged=flagged, output_func=output_func)
            output_func("You hit a mine! Game over.")
            return False

        reveal_area(row, col, mines, revealed)


def main():
    """Display the menu and play Minesweeper repeatedly."""
    while True:
        print("\n=== Minesweeper Menu ===")
        print("1. Play Minesweeper")
        print("2. Exit")

        choice = input("\nEnter choice (1/2): ").strip()

        if choice == "1":
            run_game()
            again = input("\nPlay again? (y/n): ").strip().lower()
            if again != "y":
                print("Thanks for playing!")
                break
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice! Please select 1 or 2.")


if __name__ == "__main__":
    main()
