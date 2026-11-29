#!/bin/bash
# internal-toolbox.tar.gz contains a git repo with a flag split into 4 fragments
tar -xzf internal-toolbox.tar.gz && cd internal-toolbox

# part 1 & 2: dangling commits dropped from the branch
for c in $(git fsck --dangling --no-reflogs | awk '/commit/{print $3}'); do
    git show "$c" | grep -i "flag part"
done
# part 3: fragment removed in the "clean up config" commit
git log -p --all -- src/config.py | grep -i "legacy token fragment"
# part 4: build-id in CREDITS at HEAD (closes the brace)
grep build-id CREDITS

# NCTF{REDACTED}
echo "NCTF{REDACTED}"