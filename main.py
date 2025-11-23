#!/usr/bin/env python3
"""Entry point for Stellar Mirror prototype."""
import sys
from stellar_mirror.app import StellarApp


def main():
    app = StellarApp(sys.argv)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
