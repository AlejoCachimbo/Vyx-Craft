#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [[ -n ${JAVA_HOME:-} ]]; then
    export PATH="$JAVA_HOME/bin:$PATH"
elif ! command -v javac >/dev/null 2>&1 && [[ -x /home/alejo/.cache/vyx-testserver/jdk/bin/javac ]]; then
    export PATH="/home/alejo/.cache/vyx-testserver/jdk/bin:$PATH"
fi

MC_LIBRARIES="${MC_LIBRARIES:-/home/alejo/.cache/vyx-testserver/client/mc/libraries}"
JADE_JAR="${JADE_JAR:-/home/alejo/.cache/vyx-testserver/inst-a/mods/Jade-1.21.1-NeoForge-15.11.0.jar}"

mkdir -p dist
work=$(mktemp -d dist/build.XXXXXXXX)
trap 'rm -rf "$work"' EXIT

add_jar() {
    local file=$1
    if [[ ! -f $file ]]; then
        echo "Missing required compile dependency: $file" >&2
        exit 1
    fi
    classpath="${classpath:+$classpath:}$file"
}

classpath=
# NeoForge 21.1.269 universal + client (client jar patches MC client hooks, universal provides NeoForge API)
add_jar "$MC_LIBRARIES/net/neoforged/neoforge/21.1.269/neoforge-21.1.269-universal.jar"
add_jar "$MC_LIBRARIES/net/neoforged/neoforge/21.1.269/neoforge-21.1.269-client.jar"
add_jar "$MC_LIBRARIES/net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar"
add_jar "$MC_LIBRARIES/net/neoforged/fancymodloader/loader/4.0.46/loader-4.0.46.jar"
add_jar "$MC_LIBRARIES/net/neoforged/bus/8.0.5/bus-8.0.5.jar"
add_jar "$MC_LIBRARIES/net/neoforged/mergetool/2.0.0/mergetool-2.0.0-api.jar"
add_jar "$MC_LIBRARIES/io/netty/netty-buffer/4.1.97.Final/netty-buffer-4.1.97.Final.jar"
add_jar "$MC_LIBRARIES/io/netty/netty-common/4.1.97.Final/netty-common-4.1.97.Final.jar"
add_jar "$MC_LIBRARIES/com/mojang/brigadier/1.3.10/brigadier-1.3.10.jar"
add_jar "$MC_LIBRARIES/com/mojang/datafixerupper/8.0.16/datafixerupper-8.0.16.jar"
add_jar "$MC_LIBRARIES/com/google/guava/guava/32.1.2-jre/guava-32.1.2-jre.jar"
add_jar "$MC_LIBRARIES/com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar"
add_jar "$MC_LIBRARIES/org/slf4j/slf4j-api/2.0.9/slf4j-api-2.0.9.jar"
add_jar "$MC_LIBRARIES/org/joml/joml/1.10.5/joml-1.10.5.jar"
add_jar "$MC_LIBRARIES/it/unimi/dsi/fastutil/8.5.12/fastutil-8.5.12.jar"
add_jar "$JADE_JAR"

mkdir -p "$work/classes"
javac --release 21 -proc:none -Xlint:deprecation -classpath "$classpath" -d "$work/classes" \
    src/main/java/dev/vyxcraft/clientbridge/*.java

output=dist/vyx-client-bridge-1.0.0-1.21.1.jar
jar --create --file "$work/mod.jar" --no-manifest --date=2024-01-01T00:00:00Z \
    -C "$work/classes" . -C src/main/resources .
mv "$work/mod.jar" "$output"
sha512sum "$output"
