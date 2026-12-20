"""The state port and its in-memory implementation (PC-1, PC-7, PC-20, R-11, R-12)."""

import pytest

from byoo.process import InMemoryPort, StatePort


def make() -> InMemoryPort:
    return InMemoryPort(
        stage="s0",
        records={"a": ("note", "low"), "b": ("note", "high"), "c": ("memo", None)},
        role="boss",
    )


def test_pc7_reads_and_writes_the_stage():
    """PC-7: the port reads and writes the stage."""
    port = make()
    assert port.read_stage() == "s0"
    port.write_stage("s1")
    assert port.read_stage() == "s1"


def test_pc1_status_of_a_record_is_x_p_read_through_the_port():
    """PC-1: the status of a record is read through the port; a record with none gives None."""
    port = make()
    assert port.read_status("a") == "low"
    assert port.read_status("c") is None


def test_unknown_record_is_an_error_naming_it():
    with pytest.raises(KeyError, match="zzz"):
        make().read_status("zzz")


def test_records_of_a_type_are_listed_in_a_stable_order():
    """The port lists the records of a status-bearing type."""
    assert make().records_of("note") == ("a", "b")
    assert make().records_of("none-such") == ()


def test_pc20_identifies_the_acting_role():
    """PC-20: the acting identity is bound to a role outside the base; the port reports it."""
    assert make().acting_role() == "boss"


def test_in_memory_port_satisfies_the_port_interface():
    assert isinstance(make(), StatePort)


def test_an_object_missing_a_method_is_not_a_port():
    class Half:
        def read_stage(self):
            return "x"

    assert not isinstance(Half(), StatePort)
