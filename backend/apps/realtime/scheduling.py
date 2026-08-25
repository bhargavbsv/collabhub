"""Helpers for post-commit scheduling (test-friendly)."""

from django.conf import settings
from django.db import transaction


def run_after_commit(callback) -> None:
    """Run callback after commit in production; immediately in eager test mode."""
    if getattr(settings, "REALTIME_EAGER_DISPATCH", False):
        callback()
    else:
        transaction.on_commit(callback)
