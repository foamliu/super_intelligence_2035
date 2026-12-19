#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""先论空间：一条命令完成「换版」——上传 PDF + 同步 DB 元数据 + 端到端验证。

为什么需要它：
    站点没有「更新 PDF」路由，也没有能用的 API Key；换版只能 SFTP 落文件 + 改 SQLite，
    且 page_count / fulltext 必须由站点自己的 probe_pdf() 生成（手算会和页面显示不一致）。
    这些步骤过去靠临场拼命令，容易漏、容易写错，故固化为本脚本。

首次发布（站上还没有这篇）走 submit_form.py；本脚本只用于「已有条目换 PDF」。

用法：
    set XIANLUN_PASSWORD=...           # 口令走环境变量，别写进命令行
    python publish.py --pdf tex_zh\\main.pdf --identifier 2608.07925v2
    python publish.py --pdf tex_zh\\main.pdf --identifier 2608.07925v2 --comments "中文译版，6 页正文"

退出码：0 成功；2 参数/前置校验失败；3 SSH 失败；4 上传失败；5 DB 更新失败；6 验证未通过。
"""

import argparse
import hashlib
import os
import posixpath
import sys
from pathlib import Path

BASE = os.environ.get("XIANLUN_BASE", "http://106.54.228.191")
HOST = os.environ.get("XIANLUN_HOST", "106.54.228.191")
USER = os.environ.get("XIANLUN_USER", "liuyang")
SITE_ROOT = os.environ.get("XIANLUN_ROOT", "/home/liuyang/wenyuan")
REMOTE_PY = os.environ.get("XIANLUN_PYTHON", SITE_ROOT + "/venv/bin/python")


def fail(code, msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    raise SystemExit(code)


def md5_local(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


# --------------------------------------------------------------------------- #
# 服务器端执行的同步脚本：用站点自己的 probe_pdf 生成 page_count / fulltext，
# 保证与页面显示一致。
# --------------------------------------------------------------------------- #
REMOTE_SCRIPT = r'''
import hashlib, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path

root = Path(sys.argv[1]); ident = sys.argv[2]
comments = sys.argv[3] if len(sys.argv) > 3 else None
sys.path.insert(0, str(root))
import app as wy

pdf = root / "data" / "uploads" / (ident + ".pdf")
if not pdf.is_file():
    sys.exit("PDF not found on server: %s" % pdf)

pages, fulltext = wy.probe_pdf(pdf)
blob = pdf.read_bytes()
now = datetime.now(timezone.utc).isoformat(timespec="seconds")

db = sqlite3.connect(str(root / "data" / "wenyuan.sqlite3"))
if not db.execute("SELECT 1 FROM papers WHERE identifier=?", (ident,)).fetchone():
    sys.exit("no DB row for identifier=%s" % ident)

sql = ("UPDATE papers SET pdf_path=?, pdf_size=?, pdf_sha256=?, page_count=?,"
       " fulltext=?, updated_at=?")
args = [pdf.name, len(blob), hashlib.sha256(blob).hexdigest(), pages, fulltext, now]
if comments is not None:
    sql += ", comments=?"
    args.append(comments)
sql += " WHERE identifier=?"
args.append(ident)

db.execute(sql, args)
db.commit()
row = db.execute("SELECT id,status,pdf_size,page_count,length(fulltext),comments "
                 "FROM papers WHERE identifier=?", (ident,)).fetchone()
db.close()
print("UPDATED id=%s status=%s size=%s pages=%s fulltext_chars=%s comments=%r" % row)
'''


def main():
    ap = argparse.ArgumentParser(description="先论空间：换版（上传 PDF + 同步 DB + 验证）")
    ap.add_argument("--pdf", required=True, help="本地 PDF 路径")
    ap.add_argument("--identifier", required=True, help="站上已有条目编号，如 2608.07925v2")
    ap.add_argument("--comments", help="可选：同时改写备注（如「中文译版，6 页正文」）")
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--user", default=USER)
    ap.add_argument("--root", default=SITE_ROOT, help="站点根目录")
    ap.add_argument("--password", help="不推荐；省略则读环境变量或交互输入")
    ap.add_argument("--skip-verify", action="store_true", help="只上传并同步 DB，不做 HTTP 验证")
    a = ap.parse_args()

    pdf = Path(a.pdf)
    if not pdf.is_file():
        fail(2, f"找不到 PDF：{pdf}")
    local_md5 = md5_local(pdf)
    local_size = pdf.stat().st_size

    pwd = a.password or os.environ.get("XIANLUN_PASSWORD")
    if not pwd:
        import getpass
        pwd = getpass.getpass(f"{a.user}@{a.host} 的口令：")

    try:
        import paramiko
    except ImportError:
        fail(2, "缺 paramiko：pip install paramiko")

    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        cli.connect(a.host, username=a.user, password=pwd, timeout=25)
    except Exception as exc:  # noqa: BLE001
        fail(3, f"SSH 连接失败：{exc}")

    try:
        remote_pdf = posixpath.join(a.root, "data", "uploads", a.identifier + ".pdf")

        # 1) 备份，永远可回滚；顺带打印线上现状
        cmd = (f"cp -p {remote_pdf} {remote_pdf}.bak-$(date +%Y%m%d%H%M%S) 2>/dev/null; "
               f"ls -l {remote_pdf} 2>&1 | tail -1")
        print("[1/4] 线上现状:", cli.exec_command(cmd)[1].read().decode("utf-8", "replace").strip() or "(无)")

        # 2) 传到 /tmp 再原子 mv，避免页面读到半截文件
        tmp = posixpath.join("/tmp", a.identifier + ".new.pdf")
        try:
            with cli.open_sftp() as sftp:
                sftp.put(str(pdf), tmp)
            cli.exec_command(f"mv -f {tmp} {remote_pdf}; chmod 600 {remote_pdf}")[1].channel.recv_exit_status()
        except Exception as exc:  # noqa: BLE001
            fail(4, f"SFTP 上传失败：{exc}")
        print(f"[2/4] 已上传 {local_size} bytes -> {remote_pdf}")

        # 3) 服务器端同步 DB（probe_pdf 生成 page_count / fulltext）
        rs = posixpath.join("/tmp", "_xianlun_publish.py")
        with cli.open_sftp() as sftp:
            with sftp.file(rs, "w") as fh:
                fh.write(REMOTE_SCRIPT)
        quoted = " ".join(
            "'" + s.replace("'", "'\\''") + "'"
            for s in [a.root, a.identifier] + ([a.comments] if a.comments else [])
        )
        _, o, e = cli.exec_command(f"cd {a.root} && {REMOTE_PY} {rs} {quoted}")
        out = o.read().decode("utf-8", "replace")
        err = e.read().decode("utf-8", "replace")
        rc = o.channel.recv_exit_status()
        cli.exec_command(f"rm -f {rs}")
        if rc != 0 or "UPDATED" not in out:
            fail(5, f"DB 同步失败 rc={rc}\n{out}\n{err}")
        print("[3/4]", out.strip())

        srv_md5 = cli.exec_command(f"md5sum {remote_pdf}")[1].read().decode().split()[0].upper()
        if srv_md5 != local_md5:
            fail(6, f"服务器 MD5 不一致 local={local_md5} remote={srv_md5}")
        print(f"[3/4] 服务器 MD5 == 本地 {local_md5}")
    finally:
        cli.close()

    if a.skip_verify:
        print("\n已跳过 HTTP 验证。")
        return

    # 4) HTTP 端到端验证
    import urllib.request
    try:
        with urllib.request.urlopen(f"{BASE}/abs/{a.identifier}", timeout=30) as r:
            abs_code = r.status
        with urllib.request.urlopen(f"{BASE}/pdf/{a.identifier}", timeout=60) as r:
            body, pdf_code = r.read(), r.status
            clen, ctype = r.headers.get("Content-Length"), r.headers.get("Content-Type")
    except Exception as exc:  # noqa: BLE001
        fail(6, f"HTTP 验证失败：{exc}")

    served_md5 = hashlib.md5(body).hexdigest().upper()
    if abs_code != 200 or pdf_code != 200:
        fail(6, f"/abs {abs_code}  /pdf {pdf_code}")
    if served_md5 != local_md5:
        fail(6, f"线上下载 MD5 不一致 served={served_md5} local={local_md5}")
    print(f"[4/4] /abs 200 · /pdf 200 · {len(body)} bytes · {ctype} · Content-Length={clen}")
    print(f"      线上 MD5 {served_md5} == 本地 ✅")
    print("\n发布完成。")


if __name__ == "__main__":
    main()
