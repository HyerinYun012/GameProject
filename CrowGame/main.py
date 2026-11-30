"""CrowGame executable entry point and backwards-compatible public API.

Gameplay classes live in focused modules.  Existing tools can continue to
import public names from :mod:`CrowGame.main` while this file stays responsible
only for assembling and launching the application.
"""

from __future__ import annotations

try:  # Works both as ``python main.py`` and ``python -m CrowGame.main``.
    from .game import *
except ImportError:  # pragma: no cover - exercised by the normal command file.
    from game import *


if __name__ == "__main__":
    main()
