"""FT-07: 400k-char ticket through the real CLI; nonexistent ledger + no key => cannot dispatch."""
import sys
from companion.cli import main
if __name__ == "__main__":
    main(["ask", "A" * 400_000, "--repo", "requests", "--trace", sys.argv[1]])
