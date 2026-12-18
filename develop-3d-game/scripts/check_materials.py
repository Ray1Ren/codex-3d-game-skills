#!/usr/bin/env python3
"""Inspect core glTF 2.0 material bindings. Read only, no renderer or network."""
import argparse
import json
from pathlib import Path
import struct
import sys
from urllib.parse import unquote, urlsplit


def read_asset(path):
    with path.open("rb") as f:
        if f.read(4) != b"glTF":
            f.seek(0)
            return json.load(f)
        version, length, size, kind = struct.unpack("<III4s", f.read(16))
        if (version != 2 or length != path.stat().st_size or kind != b"JSON"
                or size > length - 20):
            raise ValueError("invalid GLB 2 header or JSON chunk length")
        return json.loads(f.read(size))


def inspect(path):
    doc = read_asset(path)
    if doc.get("asset", {}).get("version") != "2.0":
        raise ValueError("expected glTF 2.0")
    notes, errors, rows = set(), set(), []

    def get(table, index):
        items = doc.get(table, [])
        if type(index) is not int or not 0 <= index < len(items):
            raise ValueError(f"bad index {table}[{index}]")
        return items[index]

    def check_file(item, tag):
        uri = item.get("uri")
        if not uri or uri.startswith("data:"):
            return
        u = urlsplit(uri)
        if u.scheme or u.netloc:
            notes.add(f"{tag}: external URL not checked")
        elif not (path.parent / unquote(u.path)).is_file():
            errors.add(f"{tag}: missing {uri}")

    for i, buf in enumerate(doc.get("buffers", [])):
        check_file(buf, f"buffers[{i}]")

    parents, paths = {}, {}
    for ni, node in enumerate(doc.get("nodes", [])):
        for child in node.get("children", []):
            get("nodes", child)
            parents[child] = ni
    for ni, node in enumerate(doc.get("nodes", [])):
        if "mesh" not in node:
            continue
        get("meshes", node["mesh"])
        names, seen, cur = [], set(), ni
        while cur is not None:
            if cur in seen:
                raise ValueError(f"cycle at node {cur}")
            seen.add(cur)
            names.append(get("nodes", cur).get("name") or f"node[{cur}]")
            cur = parents.get(cur)
        paths.setdefault(node["mesh"], []).append("/".join(reversed(names)))

    for mi, mesh in enumerate(doc.get("meshes", [])):
        for pi, prim in enumerate(mesh["primitives"]):
            mid = prim.get("material")
            mat = {} if mid is None else get("materials", mid)
            pbr = mat.get("pbrMetallicRoughness", {})
            attrs = prim["attributes"]
            tag = f"{mesh.get('name', 'mesh')}[{mi}.{pi}]"
            maps = {}
            for channel, info in (
                ("base", pbr.get("baseColorTexture")),
                ("normal", mat.get("normalTexture")),
                ("MR", pbr.get("metallicRoughnessTexture")),
                ("AO", mat.get("occlusionTexture")),
                ("emissive", mat.get("emissiveTexture")),
            ):
                if info is None:
                    continue
                tx = get("textures", info["index"])
                shift = info.get("extensions", {}).get("KHR_texture_transform", {})
                uv = shift.get("texCoord", info.get("texCoord", 0))
                if f"TEXCOORD_{uv}" not in attrs:
                    errors.add(f"{tag}: {channel} requires TEXCOORD_{uv}")
                sources = [tx["source"]] if "source" in tx else []
                for ext in tx.get("extensions", {}).values():
                    if "source" in ext:
                        sources.append(ext["source"])
                if not sources:
                    errors.add(f"{tag}: {channel} has no image source")
                for source in sources:
                    image = get("images", source)
                    if "uri" in image:
                        check_file(image, f"images[{source}]")
                    elif "bufferView" in image:
                        view = get("bufferViews", image["bufferView"])
                        get("buffers", view["buffer"])
                    else:
                        errors.add(f"images[{source}]: no uri or bufferView")
                maps[channel] = {"images": sources, "uv": uv}
            count = get("accessors", prim["indices"] if "indices" in prim
                        else attrs["POSITION"])["count"]
            mode = prim.get("mode", 4)
            tris = count // 3 if mode == 4 else max(0, count-2) if mode in (5, 6) else None
            unlit = "KHR_materials_unlit" in mat.get("extensions", {})
            rows.append(dict(
                mesh=tag, nodePaths=paths.get(mi, []),
                material=mat.get("name", f"material {mid}" if mid is not None else "default"),
                triangles=tris, maps=maps, vertexColor="COLOR_0" in attrs,
                roughnessFactor=pbr.get("roughnessFactor", 1),
                metallicFactor=pbr.get("metallicFactor", 1),
                alpha=mat.get("alphaMode", "OPAQUE"),
                doubleSided=mat.get("doubleSided", False), unlit=unlit,
                extensions=sorted(mat.get("extensions", {})),
                review=[] if unlit else
                (["no normal map"] if "normal" not in maps else []) +
                (["constant roughness"] if "MR" not in maps else []) +
                (["no base map/vertex color"] if "base" not in maps and "COLOR_0" not in attrs else [])
            ))
    if not rows:
        notes.add("no mesh primitives")
    return dict(file=str(path), primitives=rows, notes=sorted(notes), errors=sorted(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = parser.parse_args()
    try:
        report = inspect(args.asset)
    except (OSError, struct.error, TypeError, KeyError, ValueError, AttributeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in report["primitives"]:
            bindings = " ".join(k + str(v["images"]) + f'@uv{v["uv"]}'
                                for k, v in row["maps"].items())
            nodes = row["nodePaths"]
            label = ", ".join(nodes[:2]) + (f" (+{len(nodes)-2})" if len(nodes) > 2 else "")
            print(f'{label} | {row["mesh"]} | {row["material"]} | tris={row["triangles"]} '
                  f'| {bindings or "-"} VC={row["vertexColor"]} | '
                  f'R={row["roughnessFactor"]} M={row["metallicFactor"]} '
                  f'{row["alpha"]} double={row["doubleSided"]} unlit={row["unlit"]} '
                  f'| {", ".join(row["review"])}')
        for msg in report["notes"]:
            print("NOTE", msg)
        for msg in report["errors"]:
            print("ERROR", msg, file=sys.stderr)
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
