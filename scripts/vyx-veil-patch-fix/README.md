# Vyx Veil Patch Fix

Client-only NeoForge mod for Minecraft 1.21.1 and Veil 4.6.0, bundled with
Create Aeronautics. Veil's cleanup lambda sets GL_PATCH_VERTICES to 1.
The mixin restores the OpenGL default of 3 so Eclipse Shader Grass can
draw triangular patches. Veil's setup and tessellation support check stay intact.

Run `./build.sh` with JDK 21, Bash, curl and GNU coreutils. Set `JAVA_HOME`
if needed. The script verifies pinned compile dependencies and prints the
SHA-512 of `dist/vyx-veil-patch-fix-1.0.0-1.21.1.jar`. For offline builds,
set `MC_LIBRARIES` to the launcher's populated libraries directory.

Install the jar in the client's mods directory. Before updating Veil, check
that `PatchStateShard.lambda$new$1()V` still needs this fix. The mixin
requires exactly one matching constant in that method.
