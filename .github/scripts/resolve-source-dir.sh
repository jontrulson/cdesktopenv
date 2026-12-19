#!/usr/bin/env bash
# Run from the checkout, before cloning, archiving or staging the sources.
# A fork can rename the desktop tree independently of its repository name.
set -euo pipefail
export LC_ALL=C

is_desktop_tree() {
    [[ -d $1 && ! -L $1 && -f $1/configure.ac && -f $1/autogen.sh &&
       -f $1/programs/dtwm/Makefile.am && -f $1/lib/DtSvc/Makefile.am ]]
}

subdir=${CDE_SOURCE_SUBDIR:-}
if [[ -z $subdir ]]; then
    for candidate in */; do
        candidate=${candidate%/}
        is_desktop_tree "$candidate" || continue
        if [[ -n $subdir ]]; then
            echo 'Multiple desktop source trees. Set the CDE_SOURCE_SUBDIR repository variable.' >&2
            exit 1
        fi
        subdir=$candidate
    done
fi

# Only one top-level component is safe to use in Git tree expressions,
# runner environment files, guest commands and the Arch package recipe.
if [[ ! $subdir =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.+-]*$ ]] || ! is_desktop_tree "$subdir"; then
    echo 'Expected a desktop source directory with configure.ac, autogen.sh, dtwm and DtSvc.' >&2
    exit 1
fi
printf 'Desktop source directory: %s\n' "$subdir"
printf 'CDE_SOURCE_SUBDIR=%s\n' "$subdir" >> "${GITHUB_ENV:?}"
