"""Configuration simple des logs de l'application."""

import logging


def setup_logging(debug: bool = False) -> None:
    """Configure le format et le niveau des logs."""
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )