import platform

if platform.system() == "Windows":
    UP_KEY = b"H"
    DOWN_KEY = b"P"
    ENTER_KEY = (b"", b"\r", b"\n")

    import subprocess
    from msvcrt import getch  # type: ignore
    def await_keypress() -> bytes:  # type: ignore
        return getch()

    def clear_input_buffer() -> None:  # type: ignore
        subprocess.call(["cmd", "/c"])

else:  # linux & macos
    UP_KEY = "A"  # type: ignore
    DOWN_KEY = "B"  # type: ignore
    ENTER_KEY = ("", "\r", "\n")  # type: ignore

    # unix code is untested, proof of concept
    from sys import stdin
    from termios import TCSADRAIN, tcgetattr, tcsetattr  # type: ignore
    from tty import setcbreak  # type: ignore

    fileno = stdin.fileno()
    orig_terminal = tcgetattr(fileno)  # type: ignore

    def await_keypress() -> str:
        try:
            setcbreak(stdin)
            key = stdin.read(1)
        finally:
            tcsetattr(fileno, TCSADRAIN, orig_terminal)
        return key

    def clear_input_buffer() -> None:
        pass


CURSOR_UP = "\033[F"
LINE_CLEAR = "\033[K"


class SelectorMenu:
    def __init__(
        self,
        *lines: str,
        start_index: int = 0,
        selection_offset: int = 0,
        selected_prefix: str = "> ",
        unselected_prefix: str = "  ",
        finalized_prefix: str = "☑ ",
    ) -> None:
        self._lines = lines
        self._index = start_index
        self._default_index = start_index
        self._selected_prefix = selected_prefix
        self._unselected_prefix = unselected_prefix
        self._finalized_prefix = finalized_prefix
        self._selection_offset = selection_offset
        self._has_run = False
        self._has_selected = False
        self._update_lines()

    @property
    def selected(self) -> int:
        """Returns the currently stored selected index. Use after running."""
        if self._has_selected is False:
            raise IndexError("The selector has not been ran yet!")
        return self._index + self._selection_offset

    def _index_down(self) -> None:
        if self._index == len(self._lines) - 1:
            self._index = 0
        else:
            self._index = self._index+1
        self._update_lines()
        self._print()

    def _index_up(self) -> None:
        if self._index == 0:
            self._index = len(self._lines) - 1
        else:
            self._index = self._index-1
        self._update_lines()
        self._print()

    def _update_lines(self) -> None:
        self._formatted_lines = [
            f"{self._unselected_prefix}{line}" for line in self._lines
        ]
        self._formatted_lines[self._index] = (
            f"{self._selected_prefix}{self._lines[self._index]}"
        )

    def _finalize(self) -> None:
        self._formatted_lines[self._index] = (
            f"{self._finalized_prefix}{self._lines[self._index]}"
        )
        self._print()

    def _print(self) -> None:
        if self._has_run:
            for _ in range(len(self._lines)):
                print(LINE_CLEAR, end="")
                print(CURSOR_UP, end="")

        print("\n".join(self._formatted_lines))
        self._has_run = True

    @staticmethod
    def instructions() -> None:
        """Prints how to navigate the menu."""
        print("Navigate with [Up] and [Down] arrows • Confirm with [Enter]")

    def run(self) -> None:
        """Runs the selector that will store the inputed value."""
        if self._has_selected:
            raise RuntimeError(
                "This selector has already run! Reset it first."
            )

        self._print()
        while True:
            key = await_keypress()
            if key == UP_KEY:
                self._index_up()
            elif key == DOWN_KEY:
                self._index_down()
            elif key in ENTER_KEY:
                self._finalize()
                break
        clear_input_buffer()
        self._has_run = False
        self._has_selected = True

    def reset(self) -> None:
        """Reset selected values to reuse this object."""
        self._index = self._default_index
        self._has_selected = False
        self._update_lines()


if __name__ == "__main__":
    print("Example Use")

    # create selector
    selector = SelectorMenu(
        "One", "Two", "Three", "Four", "Five",
        selection_offset=1
    )

    # run selector
    selector.instructions()  # prints navigation instructions
    selector.run()

    # use selected value
    print("You selected", selector.selected)

    # reset selector for reuse
    selector.reset()
    # then u can run it again with selector.run() without error

    # test and ensure terminal was reset properly for text input
    value = input("Enter something: ")
    print("You entered", value)