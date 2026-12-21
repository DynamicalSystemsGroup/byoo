"""The two SCAT-STATEMENT constraints (WP5e-U2, merged by WP5e-U5), written from the TBox's edge types.

    uv run --frozen --package scat-tools python docs/rule-form/shapes/gen_statement.py          # the scratch shapes
    uv run --frozen --package scat-tools python docs/rule-form/shapes/gen_statement.py --plain  # as in rules.shacl

`--plain` leaves out the `x:variant` annotation that `docs/rule-form/classify.py` reads; the output is then the text
between the two marks in `packages/scat-tools/ontology/rules.shacl` (`tests/domain/test_differential.py` compares them).
"""

import sys

from scat_tools.tbox import TBOX

PLAIN = "--plain" in sys.argv

CLS = {
    "stakeholder": "Stakeholder",
    "concern": "Concern",
    "affordance": "Affordance",
    "technology": "Technology",
}
rows, senses, spellings = [], [], []
for e in TBOX.edge_types.values():
    for sp in e.spellings:
        sp = sp.casefold()
        if sp in spellings:
            continue
        spellings.append(sp)
        senses.append((sp, e.sense))
        for a, b in e.ends:
            rows.append(f'"{sp}|{CLS[a]}|{CLS[b]}"')
SPELL = ", ".join(f'"{s}"' for s in spellings)


def disj(w, f, t):
    key = f'CONCAT({w}, "|", STRAFTER(STR({f}), "#"), "|", STRAFTER(STR({t}), "#"))'
    return "(" + key + " IN (" + ", ".join(rows) + "))"


FOR = ", ".join(f'"{sp}"' for sp, sn in senses if sn == "for")
NODEC = "scat:Stakeholder, scat:Concern, scat:Affordance, scat:Technology"

NODE_OK = (
    "?@K@ rec:linkName ?nm_@K@ ; rec:reaches ?t_@K@ . ?t_@K@ a ?nc_@K@ . FILTER (?nc_@K@ IN ("
    + NODEC
    + "))"
)
FULL = (
    "$this rec:linkCount ?cnt . FILTER (?cnt >= 2) "
    "$this rec:leadText ?lead ; rec:trailText ?trail . FILTER (STRLEN(?lead) = 0 && STRLEN(?trail) = 0)"
)
ALLOK = (
    "FILTER NOT EXISTS { ?bk rec:linkOf $this . FILTER NOT EXISTS { "
    + NODE_OK.replace("@K@", "bk")
    + " } }"
)
HOPEND = (
    "?h rec:hopOf $this ; rec:word ?w ; rec:fromLink ?fl ; rec:toLink ?tl . "
    "?fl rec:linkName ?an ; rec:reaches ?a . ?tl rec:linkName ?bn ; rec:reaches ?b ."
)
JOINS = "?a a ?fc . ?b a ?tc . FILTER " + disj("LCASE(?w)", "?fc", "?tc")
GOODHOP = (
    "?gh rec:word ?gw ; rec:fromLink ?gfl ; rec:toLink ?gtl . "
    "?gfl rec:linkName ?gan ; rec:reaches ?ga . ?gtl rec:linkName ?gbn ; rec:reaches ?gb . "
    "?ga a ?gfc . ?gb a ?gtc . FILTER (?gan != ?gbn && " + disj("LCASE(?gw)", "?gfc", "?gtc") + ")"
)
ALLHOPSOK = "FILTER NOT EXISTS { ?gh rec:hopOf $this . FILTER NOT EXISTS { " + GOODHOP + " } }"


def branches():
    b = {}
    b[1] = "$this rec:linkCount ?cnt . FILTER (?cnt < 2)"
    b[2] = (
        "$this rec:linkCount ?cnt . FILTER (?cnt >= 2) $this rec:leadText ?lead ; rec:trailText ?trail . "
        "FILTER (STRLEN(?lead) > 0 || STRLEN(?trail) > 0)"
    )
    b[3] = (
        FULL
        + " ?k rec:linkOf $this . FILTER NOT EXISTS { "
        + NODE_OK.replace("@K@", "k")
        + " } BIND (?k AS ?value)"
    )
    b[4] = (
        FULL + " " + ALLOK + " ?h rec:hopOf $this ; rec:word ?w . "
        "FILTER (!(LCASE(?w) IN (" + SPELL + "))) BIND (?h AS ?value)"
    )
    b[5] = (
        FULL + " " + ALLOK + " " + HOPEND + " FILTER (LCASE(?w) IN (" + SPELL + ")) "
        "FILTER NOT EXISTS { " + JOINS + " } BIND (?h AS ?value)"
    )
    b[6] = (
        FULL + " " + ALLOK + " " + HOPEND + " FILTER (?an = ?bn) "
        "FILTER EXISTS { " + JOINS + " } BIND (?h AS ?value)"
    )
    b[7] = (
        FULL + " " + ALLOK + " " + ALLHOPSOK + " "
        "?h1 rec:hopOf $this ; rec:word ?w1 ; rec:fromLink ?f1 ; rec:toLink ?t1 . "
        "?f1 rec:reaches ?a1 . ?t1 rec:reaches ?b1 . "
        "?h2 rec:hopOf $this ; rec:word ?w2 ; rec:fromLink ?f2 ; rec:toLink ?t2 . "
        "?f2 rec:reaches ?a2 . ?t2 rec:reaches ?b2 . "
        "BIND (IF(LCASE(?w1) IN (" + FOR + '), "for", "against") AS ?sense) '
        "BIND (IF(LCASE(?w2) IN (" + FOR + '), "for", "against") AS ?sense2) '
        "FILTER (?h1 != ?h2 && ?sense != ?sense2 && ((?a1 = ?a2 && ?b1 = ?b2) || (?a1 = ?b2 && ?b1 = ?a2))) "
        'BIND ("conflict" AS ?value)'
    )
    return b


def shape(name, sev, guard, variants):
    union = " UNION ".join("{ " + body + " }" for body in branches().values())
    v = " , ".join(f'"SCAT-STATEMENT/{i}"' for i in variants)
    marked = "" if PLAIN else f" x:variant {v} ;"
    return f'''
:{name} a sh:NodeShape ;
    conform:rule "SCAT-STATEMENT" ;{marked} conform:place "statement" ;
    sh:severity {sev} ;
    sh:targetClass rec:StatementItem ;
    sh:sparql [ a sh:SPARQLConstraint ; sh:prefixes <https://w3id.org/scat/shapes> ;
        sh:select """
            SELECT DISTINCT $this ?value WHERE {{
              $this rec:inPage ?pg . ?pg rec:judgedStatus ?st . {guard}
              {union}
            }}""" ] .
'''


out = shape("StatementAtDone", "sh:Violation", 'FILTER (?st = "done")', range(1, 8))
out += shape("StatementAtDraft", "sh:Warning", 'FILTER (?st IN ("stub", "draft"))', range(1, 8))
print(out)
