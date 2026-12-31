#!/usr/bin/env python3
"""Check static crafting, smelting, smithing, stonecutting and Ars glyph recipes.

Pass a directory with the pack's server mod jars, the Minecraft extra jar and
NeoForge universal jar. Custom serializers and generated machine recipes are out
of scope. Treat unknown conditions as enabled to flag potential conflicts.
"""
from collections import defaultdict, Counter
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import zipfile


def read_jars(folder):
    recipes, tags, mods = {}, defaultdict(set), {"minecraft", "neoforge"}
    for file in sorted(folder.glob("*.jar")):
        with zipfile.ZipFile(file) as z:
            for path in z.namelist():
                if path == "META-INF/neoforge.mods.toml":
                    mods.update(m["modId"] for m in tomllib.loads(z.read(path).decode()).get("mods", []))
                match = re.fullmatch(r"data/([^/]+)/(tags/item|recipe)/(.+)\.json", path)
                if not match:
                    continue
                ns, kind, name = match.groups()
                key = ns + ":" + name
                try:
                    data = json.loads(z.read(path))
                except ValueError:
                    continue
                if kind == "recipe":
                    recipes[key] = data
                else:
                    for entry in data.get("values", []):
                        tags[key].add(entry if isinstance(entry, str) else entry["id"])
    if "minecraft:crafting_table" not in recipes or "c:ingots/steel" not in tags:
        raise ValueError("Missing vanilla or mod data. Pass the complete jar directory.")
    return recipes, tags, mods


def condition(c, mods, expand):
    """Return None for unknown conditions, including when nested under NOT."""
    if c.get("type") == "neoforge:mod_loaded":
        return c["modid"] in mods
    if c["type"] == "neoforge:tag_empty":
        return not expand(c["tag"])
    if c["type"] == "neoforge:not":
        value = condition(c["value"], mods, expand)
        return None if value is None else not value
    return None


def smithing_slots(recipe, options):
    # A literal [] is a vacant template slot in 1.21.1. A named ingredient
    # that resolves to nothing is still a broken input, even in this slot.
    return [None if recipe["template"] == [] else options(recipe["template"]),
            options(recipe["base"]), options(recipe["addition"])]


def result(d):
    out = d.get("result")
    return out.get("id") if isinstance(out, dict) else out


def scan(recipes, tags, mods):
    pack = json.loads(subprocess.check_output(["node", Path(__file__).with_name("read-recipes.js")]))
    for tag, values in pack["tags"].items():
        tags.setdefault(tag, set()).update(values)
    for tag, item in pack["excludes"]:
        tags[tag].discard(item)
    for change in pack["changes"]:
        for rid, data in recipes.items():
            attrs = dict(id=rid, mod=rid.split(":")[0], type=data.get("type"))
            if not all(attrs[k] == v for k, v in change["filter"].items()):
                continue
            if data.get("ingredient") == {"item": change["from"]}:
                data["ingredient"] = change["to"]
            if "ingredients" in data:
                data["ingredients"] = [change["to"] if i == {"item": change["from"]} else i
                                       for i in data["ingredients"]]
            for symbol, ingredient in list(data.get("key", {}).items()):
                if ingredient == {"item": change["from"]}:
                    data["key"][symbol] = change["to"]
    for f in pack["removed"]:
        if "output" in f:
            recipes = {k: d for k, d in recipes.items() if result(d) != f["output"]}
        else:
            recipes.pop(f["id"], None)
    recipes.update(pack["recipes"])

    @lru_cache(None)
    def expand(tag, seen=frozenset()):
        if tag in seen:
            return set()
        entries = tags.get(tag, [])
        return set().union(*(expand(i[1:], seen | {tag}) if i.startswith("#") else {i} for i in entries))

    special = set()

    def options(v):
        if isinstance(v, list):
            return set().union(*(options(i) for i in v))
        if isinstance(v, dict):
            if v.get("type") == "neoforge:difference":
                return options(v["base"]) - options(v["subtracted"])
            if "type" in v:
                # Opaque predicates (potions, enchantments, etc.) match only
                # identical serialized predicates. Never strip their components.
                special.add(name)
                return {json.dumps(v, sort_keys=True)}
            v = "#" + v["tag"] if "tag" in v else v.get("item", "")
        if not v:
            return set()
        tag = v.startswith("#")
        resource = v.lstrip("#")
        if ":" not in resource:
            resource = "minecraft:" + resource
        return expand(resource) if tag else {resource}

    # Index by occupied slot count and ingredient. Any valid match must accept
    # one of the items in the rarest slot of the incoming grid.
    index, grids, counts = defaultdict(set), {}, Counter()
    collisions, unresolved = [], []
    for name, d in recipes.items():
        kind = d.get("type", "").removeprefix("minecraft:")
        tables = ("crafting_shaped", "crafting_shapeless")
        if kind not in tables + ("ars_nouveau:glyph", "smelting", "blasting", "smoking", "campfire_cooking", "smithing_transform", "stonecutting"):
            continue
        if any(condition(c, mods, expand) is False for c in d.get("neoforge:conditions", [])):
            continue
        width = 0
        station = "grid" if kind in tables else kind
        if kind == "ars_nouveau:glyph":
            slots = [options(i) for i in d["inputs"]]
        elif kind == "smithing_transform":
            slots = smithing_slots(d, options)
            width = 3
        elif kind not in tables:
            slots = [options(d["ingredient"])]
            if kind == "stonecutting":
                station += ":" + result(d)
        elif kind == "crafting_shaped":
            pattern = d["pattern"]
            rows = [n for n, row in enumerate(pattern) if row.strip()]
            if not rows:
                print("Empty input:", name)
                counts["unresolved"] += 1
                unresolved.append(name)
                continue
            cols = [j for row in pattern for j, c in enumerate(row) if c != " "]
            pattern = [s[min(cols):max(cols)+1] for s in pattern[min(rows):max(rows)+1]]
            width = len(pattern[0])
            slots = [options(d["key"][c]) if c != " " else None for c in "".join(pattern)]
        else:
            slots = [options(i) for i in d["ingredients"]]
        filled = [s for s in slots if s is not None]
        if not filled or not all(filled):
            print("Empty input:", name)
            counts["unresolved"] += 1
            unresolved.append(name)
            continue
        counts["stonecutting" if kind == "stonecutting" else station] += 1
        n = len(filled)
        possible = min((set().union(*(index[station, n, i] for i in s)) for s in filled), key=len)
        for prior in sorted(possible):
            prev, w = grids[prior]
            if w and width:
                if w != width or len(prev) != len(slots):
                    continue
                mirror = slots if kind == "smithing_transform" else [s for j in range(0, len(slots), w) for s in slots[j:j+w][::-1]]
                if not any(all((a is b is None) or (a and b and not a.isdisjoint(b))
                               for a, b in zip(prev, grid)) for grid in (slots, mirror)):
                    continue
            else:
                if not matches(filled, [s for s in prev if s is not None]):
                    continue
            collisions.append((prior, name))
        for item in set.union(*filled):
            index[station, n, item].add(name)
        grids[name] = slots, width
    for a, b in collisions:
        print(a, b, "=>", result(recipes[a]), result(recipes[b]))
    print(len(special), "recipes with opaque predicates")
    print(dict(counts), len(collisions), "possible overlaps")
    if unresolved:
        raise ValueError(f"{len(unresolved)} unresolved recipes: {unresolved}")
    return collisions


def matches(left, right):
    # Bipartite matching lets two different tags share any legal concrete input.
    assigned = {}

    def assign(i, tried):
        for j, choices in enumerate(right):
            if j not in tried and not left[i].isdisjoint(choices):
                tried.add(j)
                if j not in assigned or assign(assigned[j], tried):
                    assigned[j] = i
                    return True
        return False
    return all(assign(i, set()) for i in range(len(left)))


if __name__ == "__main__":
    sys.exit(bool(scan(*read_jars(Path(sys.argv[1])))))
