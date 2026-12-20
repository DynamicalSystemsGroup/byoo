"""WP43: the template ships a cap for each of the four layers (stakeholder 6, concern 12, affordance 12, technology
12), each an upper bound; its check names no rule that is gone."""

import re

import scat_tools
from scat_tools.vault import read_vault


def test_the_template_sets_a_cap_for_every_layer(template):
    caps = read_vault(template).config.caps
    assert caps == {"stakeholder": 6, "concern": 12, "affordance": 12, "technology": 12}
    text = (template / "scat.toml").read_text(encoding="utf-8")
    assert "upper bound" in text and "not a target" in text and "link_suggestions" not in text


def test_the_template_checks_clean_and_holds_no_old_rule_id(template):
    assert scat_tools.check(root=template).problems == ()
    old = re.compile(
        r"SCAT-(DRAFT|DONE)-(?!REFUSED)|SCAT-MENTION|TABLE-SECOND|TABLE-DUPLICATE|SUGGEST"
    )
    for path in template.rglob("*"):
        if (
            path.is_file()
            and ".git" not in path.parts
            and path.suffix in {".md", ".toml", ".ipynb"}
        ):
            assert not old.search(path.read_text(encoding="utf-8")), path
