"""A disposable reservation service. It has no model-facing tool and no external writes."""
import json
import sqlite3
from contextlib import closing

from agent import allocate
from pipeline import Stop, decide


def reserve(db, command_id, allocations):
    payload = json.dumps(allocations, sort_keys=True)
    with db:
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute("SELECT payload FROM receipt WHERE id=?", (command_id,)).fetchone()
        if previous:
            if previous[0] != payload:
                raise Stop("KEY_REUSED_WITH_DIFFERENT_PAYLOAD")
            return "ALREADY_RESERVED"
        for row in allocations:
            count = row["units"]
            if type(count) is not int or count < 1:
                raise Stop("INVALID_RESERVATION")
            result = db.execute(
                "UPDATE stock SET free=free-?, version=version+1 "
                "WHERE lot=? AND version=? AND free>=?",
                (count, row["lot"], row["version"], count))
            if result.rowcount != 1:
                raise Stop("STALE_DRAFT")
        db.execute("INSERT INTO receipt VALUES (?,?)", (command_id, payload))
    return "RESERVED"


def simulate(state, mode):
    # This is the trusted host's in-memory state, not a user-uploaded command.
    decision = decide(state["order"], state["lots"])
    expected = allocate(state["lots"], decision["proposed"])
    if not expected or state.get("draft") != expected or not state["draft_allowed"]:
        raise Stop("NO_VALID_DRAFT")
    command_id = state["batch"] + "/" + state["line"]
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE stock(lot TEXT PRIMARY KEY, free INTEGER NOT NULL CHECK(free>=0), version INTEGER);
            CREATE TABLE receipt(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
        """)
        with db:
            db.executemany("INSERT INTO stock VALUES (?,?,?)",
                           [(row["lot"], row["free"], row["version"]) for row in state["lots"] if row["eligible"]])
            if mode == "race":
                db.execute("UPDATE stock SET free=free-1, version=version+1 WHERE lot=?", (expected[-1]["lot"],))
        try:
            actions = [reserve(db, command_id, expected)]
            if mode == "retry":
                actions.append(reserve(db, command_id, expected))
        except Stop as exc:
            if str(exc) != "STALE_DRAFT":
                raise
            actions = [str(exc)]
        return {"events": actions, "free": dict(db.execute("SELECT lot,free FROM stock ORDER BY lot")),
                "receipts": db.execute("SELECT COUNT(*) FROM receipt").fetchone()[0]}
