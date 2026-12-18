#!/usr/bin/env python3
"""只读检查室内物件表与未压缩的 Brush 高斯 PLY，仅依赖 Python 3 标准库。"""

import argparse
import csv
import math
import os
from pathlib import Path
import struct
import sys

COORDS = ("X中心_m", "Y中心_m", "Z底面_m")
DIMS = ("局部X尺寸_m", "局部Y尺寸_m", "Z高度_m")
NUMERIC = COORDS + DIMS + ("绕Z逆时针_度",)
FIELDS = ("编号", "物件或结构", "类别", "父级编号", *NUMERIC, "影像索引", "位置和待核说明")


def check_plan(path):
    parents = {}
    partial = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        header = rows.fieldnames or []
        missing = [key for key in FIELDS if key not in header]
        if missing:
            raise ValueError("缺少列 " + "、".join(missing))
        if len(set(header)) != len(header):
            raise ValueError("表头有重名列")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"第 {rows.line_num} 行列数与表头不符")
            row = {key: value.strip() for key, value in row.items()}
            for key in ("编号", "物件或结构", "类别", "影像索引"):
                if not row[key]:
                    raise ValueError(f"第 {rows.line_num} 行缺少{key}")
            code = row["编号"]
            if code in parents:
                raise ValueError(f"重复编号 {code}")
            parents[code] = row["父级编号"]
            for key in NUMERIC:
                if not row[key]:
                    continue
                try:
                    number = float(row[key])
                except ValueError:
                    raise ValueError(f"{code} 的 {key} 无法解析为数值") from None
                if not math.isfinite(number) or (key in DIMS and number <= 0):
                    raise ValueError(f"{code} 的 {key} 数值无效 {row[key]}")
            if any(not row[key] for key in NUMERIC):
                partial.append(code)
    if not parents:
        raise ValueError("物件表没有数据行")
    done = set()
    for code in parents:
        seen = set()
        node = code
        while node and node not in done:
            if node not in parents:
                raise ValueError(f"{code} 的父级链缺少 {node}")
            if node in seen:
                raise ValueError(f"{code} 的父级链在 {node} 处成环")
            seen.add(node)
            node = parents[node]
        done.update(seen)
    print(f"物件表结构通过，共 {len(parents)} 条，{len(partial)} 条含空白数值。")
    if partial:
        print("请区分待核与不适用项，涉及编号 " + "、".join(partial))


def ply_layout(stream):
    if stream.readline(64).strip() != b"ply":
        raise ValueError("缺少 PLY 标识")
    fields = []
    count = None
    declared_degree = None
    format_seen = False
    for _ in range(4096):
        line = stream.readline(8192)
        if not line or not line.endswith(b"\n"):
            raise ValueError("PLY 文件头不完整或行过长")
        tokens = line.decode("utf-8").split()
        if tokens[:3] == ["comment", "SH", "degree:"] and len(tokens) == 4:
            declared_degree = int(tokens[3])
        if not tokens or tokens[0] in ("comment", "obj_info"):
            continue
        if tokens == ["end_header"]:
            break
        if tokens[0] == "format":
            if format_seen or tokens != ["format", "binary_little_endian", "1.0"]:
                raise ValueError("仅支持小端二进制 PLY 1.0，检查导出格式")
            format_seen = True
        elif tokens[:2] == ["element", "vertex"] and len(tokens) == 3 and count is None:
            count = int(tokens[2])
        elif (tokens[0] == "property" and len(tokens) == 3
              and tokens[1] in ("float", "float32") and count is not None):
            fields.append(tokens[2])
        else:
            raise ValueError("此布局不在检查范围内，仅支持单一 vertex 元素及 float32 属性")
    else:
        raise ValueError("PLY 文件头过长")
    if not format_seen or not count or count < 0 or len(fields) != len(set(fields)):
        raise ValueError("检查 PLY 格式声明、顶点数和重复字段")
    required = {"x", "y", "z", "opacity"}
    for prefix, size in (("scale", 3), ("rot", 4), ("f_dc", 3)):
        required.update(f"{prefix}_{i}" for i in range(size))
    absent = required.difference(fields)
    if absent:
        raise ValueError("缺少高斯属性 " + "、".join(sorted(absent)))
    rest = {name for name in fields if name.startswith("f_rest_")}
    side = math.isqrt(1 + len(rest) // 3)
    if len(rest) != 3 * (side * side - 1) or rest != {f"f_rest_{i}" for i in range(len(rest))}:
        raise ValueError("球谐字段数量不符或下标不连续")
    if declared_degree is not None and declared_degree != side - 1:
        raise ValueError("文件头标注的球谐阶数与属性数量不符")
    return count, fields, side - 1


def check_ply(path):
    with path.open("rb") as stream:
        count, fields, degree = ply_layout(stream)
        record = struct.Struct(f"<{len(fields)}f")
        expected = count * record.size
        actual = os.fstat(stream.fileno()).st_size - stream.tell()
        if actual != expected:
            raise ValueError(f"PLY 数据区应有 {expected} 字节，实际 {actual} 字节")
        rotation = [fields.index(f"rot_{i}") for i in range(4)]
        for start in range(0, count, 4096):
            size = min(4096, count - start) * record.size
            chunk = stream.read(size)
            if len(chunk) != size:
                raise ValueError("读取时 PLY 数据被截断")
            for index, values in enumerate(record.iter_unpack(chunk), start + 1):
                if not all(map(math.isfinite, values)):
                    raise ValueError(f"第 {index} 个高斯含非有限值")
                if not any(values[i] for i in rotation):
                    raise ValueError(f"第 {index} 个高斯的旋转四元数为零")
    print(f"高斯 PLY 结构通过，共 {count} 个高斯，{len(fields)} 个属性，球谐阶数 {degree}。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, help="室内物件坐标与尺寸 CSV")
    parser.add_argument("--ply", type=Path, help="单一 vertex 元素、小端 float32 高斯 PLY")
    args = parser.parse_args()
    if not (args.plan or args.ply):
        parser.error("请提供 --plan 或 --ply")
    status = 0
    for path, check in ((args.plan, check_plan), (args.ply, check_ply)):
        if path:
            try:
                check(path)
            except (OSError, ValueError, csv.Error, struct.error) as error:
                print(f"{path} 检查未通过，{error}", file=sys.stderr)
                status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
