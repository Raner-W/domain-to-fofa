# -*- coding: utf-8 -*-
from __future__ import print_function
import argparse
import io
import sys

def normalize_domain(line):
    """
    清洗一行文本，返回域名字符串；无效行返回 None。
    规则：去空白、跳过#注释、去掉http(s)://、截掉路径/参数/锚点、统一小写、必须含'.'
    """
    s = line.strip()
    if not s:
        return None
    if s.startswith("#"):
        return None

    sl = s.lower()
    if sl.startswith("http://"):
        s = s[7:]
    elif sl.startswith("https://"):
        s = s[8:]

    for sep in ("/", "?", "#"):
        if sep in s:
            s = s.split(sep, 1)[0]

    s = s.lower()
    if "." not in s:
        return None
    return s


def convert_to_fofa(input_file, output_file):
    """
    把 input_file 里的域名转成：
    domain="a"||domain="b"||...
    并写入 output_file（UTF-8 编码）
    """
    seen = set()
    parts = []

    with io.open(input_file, "r", encoding="utf-8") as f:
        for raw in f:
            d = normalize_domain(raw)
            if not d:
                continue
            if d in seen:
                continue
            seen.add(d)
            parts.append(u'domain="{0}"'.format(d))

    result = u"||".join(parts)

    with io.open(output_file, "w", encoding="utf-8") as out:
        out.write(result)

    msg = u"转换完成：{0} 个域名 -> {1}".format(len(parts), output_file)
    try:
        print(msg)
    except Exception:
        print(msg.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(
        description="把txt里的域名转成 FOFA 查询语法：domain=\"xxx\"||domain=\"yyy\""
    )
    parser.add_argument("input", help="输入txt，一行一个域名或URL")
    parser.add_argument("output", nargs="?", default="fofa_query.txt",
                        help="输出文件名")
    args = parser.parse_args()

    try:
        convert_to_fofa(args.input, args.output)
    except IOError as e:
        msg = u"文件读写失败：{0}".format(e)
        try:
            print(msg)
        except Exception:
            print(msg.encode("utf-8"))
        sys.exit(1)


if __name__ == "__main__":
    main()
