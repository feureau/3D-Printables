"""Package entrypoint for `python -m cad_toolkit`."""

import sys

from cad_toolkit.cli import main

if __name__ == "__main__":
    sys.exit(main())
