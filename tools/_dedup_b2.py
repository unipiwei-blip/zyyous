# -*- coding: utf-8 -*-
"""B组：清理 build.py 中 ARTICLES 的重复条目，每个 id 只保留第一次出现。"""
import io, os, re

P = os.path.join(os.path.dirname(__file__), "build.py")
lines = io.open(P, encoding="utf-8").read().split("\n")

# 找到 ARTICLES = [ 与对应的 ]
start_list = next(i for i, l in enumerate(lines) if l.startswith("ARTICLES = ["))
end_list = next(i for i in range(start_list, len(lines)) if lines[i] == "]")


def entry_end(start):
    """从 dict( 开始，按括号深度找到该 dict 条目结束行。忽略字符串内括号。"""
    depth = 0
    in_str = False
    quote = None
    for j in range(start, end_list + 1):
        line = lines[j]
        k = 0
        while k < len(line):
            c = line[k]
            if in_str:
                if c == "\\":
                    k += 2
                    continue
                if c == quote:
                    in_str = False
            else:
                if c in ("'", '"'):
                    in_str = True
                    quote = c
                elif c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        return j
            k += 1
    raise RuntimeError("no end for entry at line %d" % (start + 1))


entries = []
i = start_list + 1
while i <= end_list:
    if lines[i].lstrip().startswith('dict(id="'):
        m = re.search(r'dict\(id="([^"]+)"', lines[i])
        aid = m.group(1)
        e = entry_end(i)
        entries.append((aid, i, e))
        i = e + 1
    else:
        i += 1

seen = set()
to_delete = set()
for aid, s, e in entries:
    if aid in seen:
        # 删除该重复条目，连同紧邻其上方的“# ---- 日期 新增 ----”注释行
        ds = s
        if ds - 1 >= 0 and re.match(r'^\s*#\s*-+', lines[ds - 1]):
            ds -= 1
        for x in range(ds, e + 1):
            to_delete.add(x)
        print("remove duplicate id=%s lines %d-%d" % (aid, s + 1, e + 1))
    else:
        seen.add(aid)

out = [l for idx, l in enumerate(lines) if idx not in to_delete]
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("kept %d entries; deleted %d lines" % (len(seen), len(to_delete)))
