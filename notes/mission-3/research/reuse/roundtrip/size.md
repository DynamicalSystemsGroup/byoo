# The bindings' size (D-6, R-10)

The cost of CometBFT v0.38.17's ABCI++ bindings for Python, for phase 4's trade (G5); the trade itself is not made here (default 11).

## The definitions used (R-2)

Read from the tag's source, https://github.com/cometbft/cometbft/tree/v0.38.17/proto, by `node/definitions.py` into `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto/`, never into the repository; `tests/test_definitions.py` checks the cached files against this table.
Each file's git blob hash equals the one GitHub's contents API gives for the path at the tag (read Fri 01 Jan 2027, 00:53), so each is byte-identical to the tag's.

| Path in the tag | SHA-256 | Bytes |
|---|---|---|
| `proto/tendermint/abci/types.proto` | `b0b78373a8f93c4f8a747367ba1a52f41e4d5e228ead24fe4ab71da600c33efd` | 17,799 |
| `proto/tendermint/crypto/keys.proto` | `41021beae17901ad2360d1f1ab040d7d28adb89a784fba9935fcbed638e39bac` | 385 |
| `proto/tendermint/crypto/proof.proto` | `926346f92322a8460753426c578e360c13cce5124d0d6e7245230c56b88613f7` | 891 |
| `proto/tendermint/types/params.proto` | `d4141c7d3dcb7ef207f9e46bcbddb124a1ee68aa9ae32c7abc95a4e57bd32e1c` | 3,157 |
| `proto/tendermint/types/validator.proto` | `d11afbbc8cc831f7d7e5af3a35d7f1641afd1ec0551e1f4d37ef2902d85a0b4c` | 1,411 |

The two imports the tag's source does not carry are named in the README: `google/protobuf/timestamp.proto` and `google/protobuf/duration.proto` come with the compiler, and `gogoproto/gogo.proto` is not used, its options being stripped.

## Lines (`wc -l`, Fri 01 Jan 2027, 03:56; first counted at 00:59, recounted after U3's and U4's fixes)

Hand code: the framing, the server, the generation step and the definitions' fetch.
`node/configure.py` gained 13 lines and lost 3 (`proxy_address`, and `start` without the built-in application).

```text
$ wc -l bindings/__init__.py bindings/framing.py bindings/server.py bindings/generate.py node/definitions.py
      12 bindings/__init__.py
      51 bindings/framing.py
     106 bindings/server.py
     111 bindings/generate.py
     103 node/definitions.py
     383 total
```

Hand tests, outside the bindings' cost but written with them:

```text
$ wc -l tests/test_definitions.py tests/test_framing.py tests/test_generate.py tests/test_smoke.py tests/test_server.py
      69 tests/test_definitions.py
      64 tests/test_framing.py
      77 tests/test_generate.py
      75 tests/test_smoke.py
      69 tests/test_server.py
     354 total
```

Generated, counted apart; the service module is generated but never imported, since the transport is the length-prefixed TCP connection (README):

```text
$ wc -l bindings/tendermint/*/*.py
     150 bindings/tendermint/abci/types_pb2.py
     812 bindings/tendermint/abci/types_pb2_grpc.py
      39 bindings/tendermint/crypto/keys_pb2.py
      47 bindings/tendermint/crypto/proof_pb2.py
      54 bindings/tendermint/types/params_pb2.py
      48 bindings/tendermint/types/validator_pb2.py
    1150 total
```

## Dependencies

Each runs by `uv run --with <package>==<version>`, pinned in `run.sh`, the README and `bindings/generate.py` as here; `uv.lock` and `pyproject.toml` are unchanged (default 6).
Read from each package's PyPI page through its JSON record (`https://pypi.org/pypi/<package>/json`) on Fri 01 Jan 2027, 00:52; the last release is the newest version's first upload.

| Package | Version | Used for | Licence | Last release | Page |
|---|---|---|---|---|---|
| grpcio-tools | 1.86.1 | the compiler (libprotoc 35.1) and its well-known types, at generation and in the regeneration test | Apache-2.0 | 1.86.1, 14 Dec 2026 | https://pypi.org/project/grpcio-tools/ |
| grpcio | 1.86.1 | grpcio-tools' requirement; imported only by the unused service module | Apache-2.0 | 1.86.1, 14 Dec 2026 | https://pypi.org/project/grpcio/ |
| protobuf | 7.37.1 | the generated messages' run time (they need 7.35.1 or later in the 7 series) | BSD-3-Clause | 7.37.1, 18 Dec 2026 | https://pypi.org/project/protobuf/ |
| websockets | 17.4 | the actuator worker's subscription to the node's events (WP33-U5b, `worker.md`; the ACE's ruling, `WP33-decisions.md`, Fri 01 Jan 2027, 01:50); read Fri 01 Jan 2027, 01:50 | BSD-3-Clause | 17.4, 30 Oct 2026 | https://pypi.org/project/websockets/ |

grpcio's one other requirement, typing-extensions, is already in `uv.lock` (4.16.0), so the overlay adds nothing else.
At run time the application needs protobuf alone; grpcio-tools and grpcio serve generation and its test.
websockets has no requirements of its own. Only the worker's run imports it, so the tests run without it and `compare_worker.py` needs it; it is pinned in `worker.md`'s command, which U6 folded into `run.sh` and the README.
