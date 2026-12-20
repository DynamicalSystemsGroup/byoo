# Reference checkouts

Read-only reference clones of the two test pairings, outside this repository. They are made with `git clone --no-hardlinks` from the local repositories, then `git checkout --detach <hash>`. Nothing is written to the source repositories. They are read-only by checking, not by file permissions: `scripts/check-refs.sh` fails if a reference has any uncommitted or untracked file, or if `HEAD` is not the recorded hash.

| Name | Path | Repository | Ref | Hash |
|---|---|---|---|---|
| scat-tools | /Users/z/Documents/GitHub/byoo-refs/scat-tools | github.com/DynamicalSystemsGroup/scat-tools (cloned from /Users/z/Documents/GitHub/scat-tools) | dev, ae1ba7d | ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4 |
| ant-rdf | /Users/z/Documents/GitHub/byoo-refs/ant-rdf | github.com/mzargham/ant-rdf (cloned from /Users/z/Documents/GitHub/ant-rdf) | upgrade/5-parity, head when cloned (20 Dec) | d71b34ea76413a44764623ee583852debfe4e067 |

## Verify

```
scripts/check-refs.sh
```

Exits 0 when, in each reference, `git status --porcelain` is empty and `HEAD` equals the hash in the table above. Exits non-zero and names the failing reference otherwise. It is not part of `scripts/check.sh` or CI, because the references live outside the repository.

## Recreate

```
mkdir -p /Users/z/Documents/GitHub/byoo-refs && cd /Users/z/Documents/GitHub/byoo-refs
git clone --no-hardlinks /Users/z/Documents/GitHub/scat-tools scat-tools
git -C scat-tools checkout --detach ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4
git clone --no-hardlinks /Users/z/Documents/GitHub/ant-rdf ant-rdf
git -C ant-rdf checkout --detach d71b34ea76413a44764623ee583852debfe4e067
```

Never run a write command in `/Users/z/Documents/GitHub/scat-tools` or `/Users/z/Documents/GitHub/ant-rdf`. To move a reference to a new commit, change the hash here and check out that commit in the clone.
