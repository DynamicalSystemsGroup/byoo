"""The GitHub authority adapter on a stub of GitHub's REST answers (``cases.md``, 4.1; S-1, S-4, S-5, S-6)."""

from github import ISSUER, GitHubAuthority
from rig import Rig, kinds, permissible

OCTO = {"id": 101, "login": "octo"}
MEMBERSHIPS = [
    {"state": "active", "role": "admin", "organization": {"login": "acme"}},
    {"state": "pending", "role": "member", "organization": {"login": "rival"}},
]
TEAMS = [{"id": 7, "slug": "crew", "organization": {"login": "acme"}}]


class StubGitHub:
    """GitHub's REST answers by token, in the documented shape; ``status`` and ``headers`` override every answer."""

    def __init__(self, users: dict):
        self.users, self.status, self.headers, self.down = users, None, {}, False
        self.message = "stub"

    def __call__(self, path: str, token: str) -> tuple[int, dict, object]:
        if self.down:
            raise ConnectionRefusedError("stub: no route")
        if self.status is not None:
            return self.status, self.headers, {"message": self.message}
        if token not in self.users:
            return 401, {}, {"message": "Bad credentials"}
        user = self.users[token]
        body = {"/user": user, "/user/memberships/orgs": MEMBERSHIPS, "/user/teams": TEAMS}[path]
        return 200, {"x-ratelimit-remaining": "4999"}, body


def test_github_a_verified_caller_numeric_subject_login_org_and_team_claims():
    reply, found = GitHubAuthority(StubGitHub({"gho_a": OCTO})).verify("gho_a")
    assert reply == "verified" and (found["iss"], found["sub"]) == (ISSUER, "101")
    assert found["claims"] == ["login:octo", "org:acme", "org:acme:admin", "team:acme/crew"]


def test_github_a_rejected_credential_is_not_verified():
    assert GitHubAuthority(StubGitHub({})).verify("gho_bad") == ("not verified", None)


def test_github_an_unreachable_authority_cannot_be_determined():
    stub = StubGitHub({"gho_a": OCTO})
    stub.down = True
    assert GitHubAuthority(stub).verify("gho_a") == ("cannot be determined", None)
    stub.down, stub.status = False, 502
    assert GitHubAuthority(stub).verify("gho_a") == ("cannot be determined", None)


def test_github_a_rate_limit_403_is_told_apart_from_a_refusal():
    """C-B4.2 over S-6: a 403 or 429 with ``x-ratelimit-remaining: 0``, ``retry-after`` or a rate-limit message is busy."""
    stub = StubGitHub({"gho_a": OCTO})
    authority = GitHubAuthority(stub)
    for status, headers in [(403, {"x-ratelimit-remaining": "0"}), (403, {"retry-after": "60"})]:
        stub.status, stub.headers = status, headers
        assert authority.verify("gho_a") == ("cannot be determined", None)
    stub.status, stub.headers = 429, {}
    assert authority.verify("gho_a") == ("cannot be determined", None)
    stub.status, stub.headers = 403, {"x-ratelimit-remaining": "12"}
    assert authority.verify("gho_a") == ("not verified", None)
    stub.message = "You have exceeded a secondary rate limit."  # no retry-after: still busy
    assert authority.verify("gho_a") == ("cannot be determined", None)


def test_github_through_the_base_a_team_claim_maps_and_refusals_keep_their_types():
    """C-B4.8: the adapter swaps in for the file authority with no change to the rig or the game."""
    stub = StubGitHub({"gho_a": OCTO})
    rig = Rig(GitHubAuthority(stub))
    taken = rig.call("gho_a", "take")
    assert permissible(taken) and taken["identify.actor"].subject == f"{ISSUER}#101"
    stub.status, stub.headers = 403, {"x-ratelimit-remaining": "0"}
    assert kinds(rig.call("gho_a", "take", "c3")) == ("authority unreachable",)
    stub.status = 401
    assert kinds(rig.call("gho_a", "take", "c3")) == ("credential not verified",)


def test_t1_q3_a_handle_given_up_and_taken_again_is_two_subjects():
    """T1's Q3 test form: the first holder's subject unchanged; the second holder never gets the first holder's decision."""
    stub = StubGitHub({"gho_first": OCTO})
    rig = Rig(GitHubAuthority(stub))
    first = rig.call("gho_first", "take", identity="m1")
    stub.users = {
        "gho_first": {"id": 101, "login": "octo-old"},
        "gho_second": {"id": 202, "login": "octo"},
    }
    again = GitHubAuthority(stub).verify("gho_first")[1]
    assert again["sub"] == "101" and "login:octo-old" in again["claims"]
    second = rig.call("gho_second", "take", identity="m1")
    assert second["identify.actor"] != first["identify.actor"]
    assert not getattr(second["decide.decision"], "repeat", False)
