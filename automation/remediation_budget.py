"""Durable local reservations for the autonomous PR remediation loop."""

import sqlite3
from contextlib import closing

from .review_loop import MAX_ATTEMPTS, valid_submission


class RemediationBudget:
    """Reserve attempts in one operator-owned database outside the PR checkout.

    All workers for a PR must share this database on a filesystem with SQLite
    locking support. The authorization callback checks that the current session
    permits remediation for the supplied submission. The writer remains
    responsible for checking authorization and enforcing the expected head
    when publishing, since reservation happens before external work.
    """

    def __init__(self, database, *, authorize):
        self.database = database
        self.authorize = authorize

    def reserve(self, submission):
        """Commit and return the attempt ordinal, or deny with None."""
        if (
            not valid_submission(submission)
            or submission.number >= 2**63
            or self.authorize(submission) is not True
        ):
            return None

        key = (submission.repository.lower(), submission.number)
        with closing(sqlite3.connect(self.database, timeout=3.0)) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS remediation_attempts (
                    repository TEXT NOT NULL,
                    pr_number INTEGER NOT NULL,
                    attempts INTEGER NOT NULL CHECK (attempts > 0),
                    PRIMARY KEY (repository, pr_number)
                )
            """)
            row = connection.execute(
                "SELECT attempts FROM remediation_attempts WHERE repository = ? AND pr_number = ?",
                key,
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT INTO remediation_attempts (repository, pr_number, attempts) VALUES (?, ?, 1)",
                    key,
                )
                return 1

            attempts, = row
            if type(attempts) is not int or not 1 <= attempts < MAX_ATTEMPTS:
                return None
            connection.execute(
                "UPDATE remediation_attempts SET attempts = ? WHERE repository = ? AND pr_number = ?",
                (attempts + 1, *key),
            )
            return attempts + 1
