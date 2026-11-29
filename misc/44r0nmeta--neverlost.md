## neverlost — flag split across git history

The `internal-toolbox` repo (HEAD = `main`) has only 5 clean commits, but the flag is split into **4 fragments**, two of them in commits that were removed from the branch yet never garbage-collected (**dangling commits**, found with `git fsck --dangling`).

### Fragments

| Part | Location | Fragment |
|---|---|---|
| 1/4 | **dangling** commit `bf3475b` (`.env`, `FLAG_PART1=`) | `NCTF{REDACTED}` |

### Recovery
```
git fsck --dangling --no-reflogs        # reveals bf3475b and 9736b80
git show bf3475b                         # part 1
git show 9736b80                         # part 2
git log -p --all -- src/config.py        # part 3 (deleted line)
grep build-id CREDITS                    # part 4
```

### Flag
```
NCTF{REDACTED}
```
Reads: *"dangling commits never die"*.