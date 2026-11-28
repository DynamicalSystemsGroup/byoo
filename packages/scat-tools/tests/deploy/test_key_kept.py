"""WP53-R1, R2: the key stays in the keychain until the person resets it. Stand-in `security` only (the rig sets
SCATLAB_SECURITY): the real keychain is never touched."""

STOP = {"SCATLAB_A_STOP": "stop"}


def test_start_with_no_item_makes_one_and_a_second_start_reuses_it(rig):
    assert not rig.item()
    rig.run("start", **STOP)
    (first,) = rig.keys_seen()
    assert rig.key() == first and len(first) == 64
    rig.run("start", **STOP)
    assert rig.keys_seen() == [first]  # nothing was written the second time
    assert rig.key() == first
    assert (rig.stub / "env-in").read_text() == f"SCAT_MCP_KEY={first}\n"  # the server got that key


def test_stop_and_a_failed_start_leave_the_item(rig):
    rig.run("start", **STOP)
    key = rig.key()
    rig.run("stop")
    assert rig.key() == key
    rig.run("start", STUB_FAIL_RUN="1")
    assert rig.key() == key
    rig.nothing_left()


def test_a_signalled_session_keeps_the_item(rig):
    proc = rig.start_bg()
    key = rig.key()
    proc.terminate()  # the exit handler's route for TERM
    proc.wait(timeout=30)
    assert rig.key() == key
    rig.nothing_left()


def test_a_new_build_adopts_the_item_that_exists(rig):
    # an item made by an earlier build (here: written directly into the stand-in keychain)
    (rig.stub / "keychain").mkdir(exist_ok=True)
    rig.keyfile.write_text("e" * 64)
    r = rig.run("start", **STOP)
    assert r.returncode == 0, r.stdout
    assert rig.keys_seen() == []  # no key was made and none written
    assert not rig.called("security(stdin) add-generic-password")
    assert (
        rig.stub / "env-in"
    ).read_text() == "SCAT_MCP_KEY=" + "e" * 64 + "\n"  # the swap serves it
    assert rig.key() == "e" * 64


def test_an_empty_item_is_replaced_not_adopted(rig):
    (rig.stub / "keychain").mkdir(exist_ok=True)
    rig.keyfile.write_text("")
    rig.run("start", **STOP)
    assert len(rig.key()) == 64 and len(rig.keys_seen()) == 1


def test_reset_key_when_stopped_replaces_the_item_and_says_every_chat_needs_it(rig):
    rig.run("start", **STOP)
    (first,) = rig.keys_seen()
    r = rig.run("reset-key")
    assert r.returncode == 0, r.stdout
    assert rig.key() != first and len(rig.key()) == 64
    assert "Every chat" in r.stdout and "new key" in r.stdout
    assert "Copy key" in r.stdout
    assert len(rig.called("docker run")) == 1  # reset started no server of its own
    assert rig.key() not in r.stdout
    r = rig.run("start", **STOP)  # the next start serves the new key
    assert (rig.stub / "env-in").read_text() == f"SCAT_MCP_KEY={rig.key()}\n"


def test_reset_key_while_running_restarts_the_server_with_the_new_key(rig):
    proc = rig.start_bg()
    first = rig.key()
    runs_before = len(rig.called("docker run"))
    r = rig.run("reset-key")
    assert r.returncode == 0, r.stdout
    new = rig.key()
    assert new != first
    assert len(rig.called("docker run")) == runs_before + 1
    assert (rig.stub / "env-in").read_text() == f"SCAT_MCP_KEY={new}\n"
    assert new not in r.stdout and not [c for c in rig.calls_list() if new in c]
    assert (
        rig.ui_lines()[:1] == ["running"]
        and rig.ui_lines()[2] == "https://fake-mac.tail1234.ts.net/mcp"
    )
    rig.stop_bg(proc)
    assert rig.key() == new  # Stop keeps the new key too
    rig.nothing_left()


def test_reset_key_that_cannot_be_kept_changes_nothing(rig):
    rig.run("start", **STOP)
    key = rig.key()
    r = rig.run("reset-key", STUB_FAIL_KEYCHAIN="1")
    assert r.returncode == 1 and "keychain" in r.stdout
    assert rig.key() == key


def test_copy_key_when_stopped_says_so_though_the_key_is_kept(rig):
    rig.run("start", **STOP)
    assert rig.item()
    r = rig.run("copy-key")
    assert r.returncode == 1 and "no key" in r.stdout and rig.clip() == ""


def test_a_failed_restart_in_reset_key_is_a_problem_the_app_shows(rig):
    proc = rig.start_bg()
    r = rig.run("reset-key", STUB_FAIL_RUN="1")
    assert r.returncode == 1 and "would not start" in r.stdout
    assert rig.ui_lines()[0] == "problem"
    rig.stop_bg(proc)
