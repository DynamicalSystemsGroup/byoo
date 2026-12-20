"""R-14: the in-memory ledger passes the contract suite."""

import pytest
from ledger_contract import LedgerContract

from byoo.tiers import InMemoryLedger, WaiverLedger


class InMemoryHarness:
    """A restart of an in-memory store keeps what it holds: a reopen is the same store's content."""

    def new(self):
        return InMemoryLedger()

    def reopen(self, ledger):
        return InMemoryLedger(ledger.records())

    def clone(self, ledger):
        return InMemoryLedger(ledger.records())

    def merge(self, a, b):
        return InMemoryLedger((*a.records(), *b.records()))


class TestInMemoryLedger(LedgerContract):
    @pytest.fixture
    def harness(self):
        return InMemoryHarness()


def test_in_memory_ledger_is_a_waiver_ledger():
    assert isinstance(InMemoryLedger(), WaiverLedger)


def test_the_stand_in_is_not_shared_between_instances():
    a, b = InMemoryLedger(), InMemoryLedger()
    from ledger_contract import waiver

    a.append(waiver())
    assert b.records() == ()
