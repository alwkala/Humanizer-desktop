"""
engine/discourse_tracker.py
Cross-paragraph and document-wide discourse state tracker.
Maintains stateful occurrence counts of repetitive connectives across
chunks/paragraphs in Word documents and long text processing sessions.
"""

from typing import Dict, Set


class DiscourseSessionTracker:
    """
    Maintains session-level discourse memory across multiple paragraphs
    or chunks, ensuring that connector rebalancing and variety are applied
    holistically across the entire document.
    """

    def __init__(self):
        self.connector_counts: Dict[str, int] = {}
        self.seen_connectors: Set[str] = set()
        self.total_words: int = 0
        self.paragraphs_processed: int = 0

    def register_occurrence(self, connector_key: str) -> int:
        """Records an occurrence of a connector and returns its new cumulative count."""
        count = self.connector_counts.get(connector_key, 0) + 1
        self.connector_counts[connector_key] = count
        self.seen_connectors.add(connector_key)
        return count

    def get_count(self, connector_key: str) -> int:
        """Returns the cumulative count of a connector across the session."""
        return self.connector_counts.get(connector_key, 0)

    def should_replace(self, connector_key: str) -> bool:
        """
        Determines if an occurrence of a connector should be rotated.
        If it has been observed previously in the document, it should be rebalanced.
        """
        return self.connector_counts.get(connector_key, 0) > 1

    def add_words(self, count: int) -> None:
        """Updates total word count across paragraphs."""
        self.total_words += count
        self.paragraphs_processed += 1
