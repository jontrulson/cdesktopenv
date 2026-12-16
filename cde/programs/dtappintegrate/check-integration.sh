#!/bin/sh
# Exercise the generated script as an ordinary user with an isolated target.
set -eu
script=$PWD/dtappintegrate
tmp=$(mktemp -d "${TMPDIR:-/tmp}/dtappintegrate.XXXXXXXX")
trap 'rm -rf "$tmp"' 0
cd "$tmp"
mkdir -p bin src/dt/appconfig/types/C src/dt/appconfig/icons/fr \
    src/dt/appconfig/appmanager/C/Tools 'test target'

# Only the initial privilege check uses the caller's PATH.
printf '%s\n' '#!/bin/sh' 'echo "uid=0(root)"' > bin/id
printf '%s\n' '#!/bin/sh' 'echo "$PWD/log"' > bin/mktemp
chmod +x bin/id bin/mktemp
export PATH="$tmp/bin:$PATH"

echo sample > 'src/dt/appconfig/types/C/sample file.dt'
echo ignored > src/dt/appconfig/types/C/other
echo icon > src/dt/appconfig/icons/fr/example.pm

"$KSH" "$script" -s "$tmp/src" -t "$tmp/test target"
cmp 'src/dt/appconfig/types/C/sample file.dt' 'test target/types/C/sample file.dt'
test -L 'test target/appmanager/C/Tools'
test -L 'test target/icons/fr/example.pm'
test ! -e 'test target/types/C/other'

"$KSH" "$script" -u -s src -t 'test target' -l C
test ! -L 'test target/types/C/sample file.dt'
test -L 'test target/icons/fr/example.pm'
"$KSH" "$script" -s src -t 'test target' -l C
test -L 'test target/types/C/sample file.dt'
