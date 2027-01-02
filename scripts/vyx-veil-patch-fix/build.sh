#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n ${JAVA_HOME:-} ]]; then
    export PATH="$JAVA_HOME/bin:$PATH"
elif ! command -v javac >/dev/null 2>&1 && [[ -x /home/alejo/.cache/vyx-testserver/jdk/bin/javac ]]; then
    export PATH="/home/alejo/.cache/vyx-testserver/jdk/bin:$PATH"
fi

mkdir -p dist/deps
work=$(mktemp -d dist/build.XXXXXXXX)
trap 'rm -rf "$work"' EXIT

# Use an installed NeoForge libraries tree when supplied, or cache pinned jars.
dependency() {
    local path=$1 digest=$2 file="dist/deps/${1##*/}"
    if [[ -n ${MC_LIBRARIES:-} ]]; then
        file="$MC_LIBRARIES/$path"
    elif [[ ! -f $file ]]; then
        curl -fsSL --retry 2 "https://maven.neoforged.net/releases/$path" -o "$work/download"
        echo "$digest  $work/download" | sha256sum -c --status
        mv "$work/download" "$file"
    fi
    echo "$digest  $file" | sha256sum -c -
    classpath="${classpath:+$classpath:}$file"
}

classpath=
dependency net/fabricmc/sponge-mixin/0.16.4+mixin.0.8.7/sponge-mixin-0.16.4+mixin.0.8.7.jar \
    921a2ca066d82d15d2939efd5eb22754e308db74b1e4277130a76625c3638dfd
dependency net/neoforged/fancymodloader/loader/4.0.46/loader-4.0.46.jar \
    1afc372034a4ae019d1c3ad18e3dca2c3b34667fcf69cf7e4e562b9ac86ff139
dependency net/neoforged/mergetool/2.0.0/mergetool-2.0.0-api.jar \
    0260881294d8b218afe3d673f084d3745a55c28b35205d07d5e62d7f22202a00

javac --release 21 -proc:none -classpath "$classpath" -d "$work/classes" \
    src/main/java/dev/vyxcraft/veilpatch/{VyxVeilPatchFix,mixin/PatchStateShardMixin}.java
output=dist/vyx-veil-patch-fix-1.0.0-1.21.1.jar
jar --create --file "$work/mod.jar" --no-manifest --date=2024-01-01T00:00:00Z \
    -C "$work/classes" . -C src/main/resources .
mv "$work/mod.jar" "$output"
sha512sum "$output"
