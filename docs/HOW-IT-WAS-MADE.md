# The PhotonIP showcase — how the dies and their shots were made

Working notes for anyone reproducing the four chips in
`pryzmatpl/photonip-showcase`.

## 1. Where the run tree lives, and what the daemon sees

The gateway is itself a container, so a `-v` path that exists in the gateway
does **not** exist for the Docker daemon. The daemon resolves it differently
and silently mounts an empty directory — the tool then reports a missing
file, which looks like a missing artefact and is not.

The mapping in this deployment:

| what you see | where the daemon sees it |
|---|---|
| `/home/node/.jaisiu/workspace/jaisiu` (the gateway) | `/PRIZM/Workspace/jaisiu` in the **worker's** namespace, `/mnt/temp2/PRIZM/Workspace/jaisiu` on the **host** |
| `/workspace` (the worker) | `/home/piotro` on the host |
| `/home/piotro/granit-lane` (the host) | the same path for the daemon |

**The rule that saved the most time:** run the render **on the host over
SSH**, where `/home/piotro/<lane>` is the path the daemon resolves. A
`docker run` issued from the gateway or from a job worker needs the path
translated first, and there are three namespaces in play.

`packages/photonip/src/devices/host-path.ts` derives the mapping from
`/proc/self/mountinfo` — use it rather than hand-writing a `-v`.

## 2. The renderer

```bash
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
  --mount type=tmpfs,destination=/tmp,tmpfs-mode=1777 \
  -v "$LANE":/lane -v "$LANE/out":/out \
  --entrypoint python3 photonip/openlane2:ihp-v3.0.0.dev23-klayout \
  /lane/shots/routed-gds.py /lane/gds/top_routed.gds /out/die.png --size 2400 --style flow
```

That image is the only local one with the **Python** `klayout` module
(`import klayout.db`). The bare `ghcr.io/tinytapeout/openlane2` image does
not have it.

**Never redirect a remote command's stdout into a file you also want the
remote to keep.** `ssh host 'cat file' > local` truncates the *remote* file
when the shell on the remote resolves `>` — it destroyed two rendered PNGs
once. Use `scp`, and verify with `sha256sum` on both sides.

## 3. The sidecars, and the gap in one of them

- `xr64-die-geometry.py` → the die's identity: digest, top cell, bbox and
  the per-layer shape count, read out of the layout database. It **carries
  the digest**, so a picture can be proven to be of a named die.
- `def2svg.py --counts-json` → the instance / net / segment / via counts, read
  out of the DEF. It carries **no digest**: it binds to a DEF, not to a die.

So a counts sidecar alone cannot prove it describes the die next to it. Ship
the DEF alongside, or repeat the count from the shipped DEF.

**Do not hand-parse a DEF's routing.** The grammar has `*` wildcard
coordinates and `NEW` records that carry either a path or a via cell:

```
+ ROUTED Metal2 ( 273120 993300 ) ( * 996240 )
NEW Metal2 ( 273120 996240 ) ( 275040 * )
NEW Metal1 ( 273120 993300 ) Via1_YY
```

A regex that ignores `*` mis-counts by two orders of magnitude. Use
`def2svg.py` — it is the producer, and it is right.

## 4. The counts are verifiable

Regenerating the counts sidecar from the DEF reproduces the published file
**byte for byte**:

```bash
python3 scripts/photonip-shots/def2svg.py <harden>/pnr/top_detail.def \
  placement.svg --no-routing --points --counts-json counts.json
```

That is the check to run before publishing any number.

## 5. Two dies, two GDS files — pick one and bind to it

The showcase tree holds **two** routed GDS per digital design, from different
iterations:

| design | `gds/top_routed.gds` | `harden/gds/top_routed.gds` |
|---|---|---|
| granit-lmx-32 | 173 727 358 B (`7de1f64d…`) | 143 063 732 B (`7e7914af…`) |
| xr64-64 | 347 747 722 B (`d92051af…`) | 246 452 914 B (`e32216b9…`) |

The `harden/` copy is the one the flow's own gate ledger, reports and
geometry sidecar describe. **The tree and the release asset must carry the
same bytes under the same name**, or the manifest and the asset disagree —
which happened, and was fixed by re-uploading the asset.

## 6. Shipping a 143–246 MB GDS

GitHub rejects a blob over 100 MB. The pattern that works:

```bash
gzip -1 -n -c top_routed.gds > top_routed.gds.gz
```

with an identity record beside it carrying **both** digests — the compressed
asset's own, and the source's — so CI can prove the asset expands to the die
the record names:

```bash
gunzip -c top_routed.gds.gz | sha256sum   # must equal sourceSha256
```

## 7. What the community gets that is worth having

- Two **routed** dies on an **open PDK**, with their gate ledgers unedited —
  24 and 26 open blockers, named.
- The gate ledger as the authority: density, antenna, DRC, timing and
  sign-off failures, in the flow's own words.
- Pictures **bound to bytes** by digest, with a CI gate that refuses a
  picture naming a die the release does not ship.
- Two photonic blocks that are DRC-clean, with the four limitations of each
  stated verbatim.
