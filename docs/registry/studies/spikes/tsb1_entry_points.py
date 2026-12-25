"""Spike for TS-B1 (option B, entry points): what does entry-point discovery give a registry, and at what cost?

Questions:
  Q1. Do the uv workspace members, installed editable, expose their entry points through importlib.metadata?
  Q2. Can a registry list an entry's name, its `module:attribute` value and its distribution's version
      without importing the entry's code?
  Q3. Can it read the entry's when-and-why attributes without importing its code (a data file shipped in the
      distribution's metadata)?
  Q4. Can two versions of one distribution be found side by side in one environment?
  Q5. Does a fourth entry need any change to the registry's code (only a new distribution on the path)?
  Q6. For an editable workspace member, can a descriptor file in the package source be read without
      importing the package (the hybrid F)?

Run from the repository root (nothing is installed, no pyproject or lock is touched; the synthetic
distributions are written to a scratch directory given as the first argument, default a new temporary one):
    uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_entry_points.py [scratch-dir]
Exit 1 if an expectation recorded in tsb1_entry_points.out.txt fails.
"""

import importlib.metadata as md
import sys
import tempfile
import time
from pathlib import Path

GROUP = "byoo.process_ontologies"  # a spike group name; the real one would be chosen by WP6b-2 B0
SENTINEL = "tsb1_sentinel_entry"  # a module that raises if imported

failures = []


def expect(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def dist(root: Path, name: str, version: str, entries: dict, attributes_ttl: str | None):
    norm = name.replace("-", "_")
    info = root / f"{norm}-{version}.dist-info"
    info.mkdir(parents=True)
    (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
    lines = [f"[{GROUP}]"] + [f"{k} = {v}" for k, v in entries.items()]
    (info / "entry_points.txt").write_text("\n".join(lines) + "\n")
    if attributes_ttl is not None:
        (info / "byoo-entry.ttl").write_text(attributes_ttl)
    (info / "RECORD").write_text("")


ATTR = """@prefix e: <urn:spike:entry#> .
e:entry e:name "{name}" ; e:version "{version}" ;
  e:whoActs "agents propose, people decide" ; e:cites "role:reviewer" .
"""

# Q1: the real workspace members (editable installs made by uv from the workspace)
scat = [
    e for e in md.entry_points(group="console_scripts") if e.dist and e.dist.name == "scat-tools"
]
print("Q1 workspace member scat-tools console_scripts:", sorted((e.name, e.value) for e in scat))
expect("Q1 an editable workspace member's entry points are listed", len(scat) == 2)
direct = md.distribution("scat-tools").read_text("direct_url.json") or ""
print("Q1 scat-tools direct_url.json dir_info:", direct[direct.find('"dir_info"') :].strip())
expect("Q1 the member is an editable install", '"editable":true' in direct.replace(" ", ""))
ant_groups = {e.group for e in md.distribution("ant-entry").entry_points}
print("Q1 ant-entry declares entry-point groups:", sorted(ant_groups) or "none")

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="tsb1-ep-"))
p1, p2, p3 = root / "path1", root / "path2", root / "path3"
for p in (p1, p2, p3):
    if p.exists():
        raise SystemExit(f"{p} exists; give an empty scratch directory")
dist(
    p1,
    "demo-process",
    "1.0",
    {"demo": f"{SENTINEL}:INSTALLED"},
    ATTR.format(name="demo", version="1.0"),
)
dist(
    p2,
    "demo-process",
    "2.0",
    {"demo": f"{SENTINEL}:INSTALLED"},
    ATTR.format(name="demo", version="2.0"),
)
dist(p3, "fourth-process", "0.1", {"fourth": f"{SENTINEL}:FOURTH"}, None)
(p1 / f"{SENTINEL}.py").write_text("raise RuntimeError('the entry code was imported')\n")
sys.path[:0] = [str(p1), str(p2), str(p3)]

# Q2: list without importing
t0 = time.perf_counter()
found = md.entry_points(group=GROUP)
elapsed = (time.perf_counter() - t0) * 1000
rows = sorted((e.name, e.value, e.dist.name, e.dist.version) for e in found)
print("Q2 entries in group:", rows, f"({elapsed:.1f} ms)")
expect(
    "Q2 name, value and version listed",
    ("demo", f"{SENTINEL}:INSTALLED", "demo-process", "1.0") in rows,
)
expect("Q2 the entry's module was not imported", SENTINEL not in sys.modules)

# Q3: attributes from a data file in the distribution's metadata directory
demo = next(e for e in found if e.name == "demo")
ttl = demo.dist.read_text("byoo-entry.ttl")
print("Q3 attributes read from the dist-info file:", (ttl or "").splitlines()[1].strip())
expect("Q3 attributes read without import", ttl is not None and SENTINEL not in sys.modules)
expect(
    "Q3 entry points alone carry no attributes (only name = module:attribute)",
    demo.value.count(":") == 1,
)

# Q4: two versions of one distribution
all_versions = sorted(d.version for d in md.distributions() if d.metadata["Name"] == "demo-process")
ep_versions = sorted(e.dist.version for e in md.entry_points(group=GROUP) if e.name == "demo")
print(
    "Q4 distributions() sees versions:",
    all_versions,
    "; entry_points() returns versions:",
    ep_versions,
)
expect(
    "Q4 entry_points() de-duplicates one distribution name: only the first on the path",
    ep_versions == ["1.0"],
)
expect("Q4 distributions() still sees both", all_versions == ["1.0", "2.0"])

# Q5: a fourth entry is a new distribution, no registry code change
expect("Q5 a fourth distribution is found by the same call", "fourth" in {e.name for e in found})

# Q6: a descriptor shipped in an editable member's package source, found without importing the package
import importlib.util

print(
    "Q6 files() of the editable ant-entry:",
    sorted(str(f) for f in md.files("ant-entry"))[:1],
    "...",
)
expect(
    "Q6 files() of an editable install lists no package source (only the .pth and dist-info)",
    not any(str(f).startswith("ant_entry/") for f in md.files("ant-entry")),
)
spec = importlib.util.find_spec("ant_entry")
ttl_path = Path(spec.submodule_search_locations[0]) / "domain" / "ant.ttl"
head = ttl_path.read_text().count("owl:versionInfo")
print("Q6 ant_entry located by find_spec; domain/ant.ttl holds owl:versionInfo lines:", head)
expect("Q6 a data file in the package read without importing it", "ant_entry" not in sys.modules)

# loading (operating) does import, as it must
try:
    demo.load()
    expect("load() imports the entry", False)
except RuntimeError as e:
    expect(f"load() imports the entry ({e})", True)

print("RESULT:", "pass" if not failures else f"{len(failures)} failed")
sys.exit(1 if failures else 0)
