#!/usr/bin/env python3
"""把中文译版 PDF 通过网页表单上传到先论空间 http://106.54.228.191/ 。

为什么要走表单而不是 API：
    /api/v1/papers 需要 WY_API_KEY（只在服务器 systemd EnvironmentFile 里），
    本机没有 Key 时一律 401；网页表单登录后即可提交，是当前唯一可用通道。

用法：
    python submit_form.py --pdf tex_zh\\main.pdf --title "中文标题" \\
        --authors "Yang Liu, ..." --abstract-file tex_zh\\abstract_zh.txt \\
        --category cs.AI --license "arXiv 永久许可" --email me@example.com

⚠️ 口令不要写进命令行（会进命令历史）：省略 --password，脚本会交互提示输入，
   或提前设环境变量 XIANLUN_PASSWORD。

退出码：0 成功；2 参数/前置校验失败；3 登录失败；4 提交被拒；5 提交后校验未通过。
"""

import argparse
import getpass
import os
import re
import sys
from pathlib import Path

BASE = os.environ.get("XIANLUN_BASE", "http://106.54.228.191")

CATEGORIES = [
    "cs.AI", "cs.CL", "cs.CV", "cs.LG", "cs.SE", "cs.DC", "math.OC",
    "math.ST", "eess.SP", "physics", "q-bio", "econ", "med", "edu",
]

# ⚠️ 以 /submit 页面上的单选项为准（与 /api/v1/schema 的白名单不同）
LICENSES = [
    "CC BY 4.0", "CC BY-SA 4.0", "CC BY-NC-SA 4.0",
    "CC BY-NC-ND 4.0", "arXiv 永久许可", "仅限浏览",
]

CSRF_RE = re.compile(r'name="_csrf"\s+value="([^"]+)"')
ERR_RE = re.compile(r'class="[^"]*error[^"]*"[^>]*>([^<]{2,120})<')
ID_RE = re.compile(r"/abs/([A-Za-z0-9][A-Za-z0-9._-]*)")


def get_csrf(session, url):
    """取页面里的 _csrf；页面没这个字段时返回空串（登录页就走这条路）。

    ⚠️ 实测：/login 的表单**不带** _csrf（也不下发 cookie），
        /submit 的表单**带** _csrf。所以这里不能把「没有」当成错误。
    """
    try:
        r = session.get(url, timeout=30)
    except Exception as exc:  # noqa: BLE001 - 交给调用方分类
        raise RuntimeError(f"连不上 {url}：{exc}") from exc
    m = CSRF_RE.search(r.text)
    return m.group(1) if m else ""



def fail(code, msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(code)


def pdf_page_count(path):
    """尽量数 PDF 页数；数不出来返回 None（不阻塞上传）。"""
    try:
        from pypdf import PdfReader  # 可选依赖
        return len(PdfReader(str(path)).pages)
    except Exception:
        pass
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    n = len(re.findall(rb"/Type\s*/Page[^s]", data))
    return n or None


def build_parser():
    p = argparse.ArgumentParser(
        description="上传中文译版 PDF 到先论空间（网页表单通道）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="category 可选：" + ", ".join(CATEGORIES)
        + "\nlicense 可选：" + " / ".join(LICENSES),
    )
    p.add_argument("--pdf", required=True, help="要上传的 PDF（不是 ZIP）")
    p.add_argument("--title", required=True, help="中文标题，4–200 字符")
    p.add_argument("--identifier", default="",
                   help="可选：自定义编号，兼容 arXiv（如 2310.08560v2）；留空由平台自动分配 WY-YYYY-NNNN")
    p.add_argument("--authors", required=True, help="作者，逗号分隔")
    p.add_argument("--abstract-file", help="中文摘要文本文件（UTF-8）")
    p.add_argument("--abstract", help="中文摘要（与 --abstract-file 二选一）")
    p.add_argument("--category", required=True, help="学科分类，见 epilog")
    p.add_argument("--license", required=True, help="许可协议，见 epilog")
    p.add_argument("--email", required=True, help="登录邮箱（同时作为 submitter_email）")
    p.add_argument("--password", help="不推荐：优先交互输入或环境变量 XIANLUN_PASSWORD")
    p.add_argument("--submitter-name", help="提交人姓名，默认取作者第一位")
    p.add_argument("--affiliation", default="", help="机构，<=200 字符")
    p.add_argument("--keywords", default="", help="逗号分隔，<=300 字符")
    p.add_argument("--comments", default="", help="备注（页数/授权），<=200 字符")
    p.add_argument("--crosslist", default="", help="交叉分类，可留空")
    p.add_argument("--source-url", default="", help="原文链接，会拼进备注做溯源")
    p.add_argument("--source-note", default="", help="授权说明，会拼进备注")
    p.add_argument("--base", default=BASE, help=f"站点基址，默认 {BASE}")
    p.add_argument("--dry-run", action="store_true", help="只做前置校验，不提交")
    return p


def preflight(args, pdf):
    """本地校验；返回 (abstract, comments, submitter)。"""
    if pdf.suffix.lower() != ".pdf":
        fail(2, f"表单只收 PDF（不是 ZIP）：{pdf.name}")
    if pdf.stat().st_size > 50 * 1024 * 1024:
        fail(2, f"PDF 超过 50 MB：{pdf.stat().st_size} bytes")
    if args.category not in CATEGORIES:
        fail(2, f"category 不在白名单：{args.category}\n可选：{', '.join(CATEGORIES)}")
    if args.license not in LICENSES:
        fail(2, f"license 不在白名单：{args.license}\n可选：{' / '.join(LICENSES)}")
    if len(args.title.strip()) < 4:
        fail(2, "title 至少 4 个字符")

    abstract = args.abstract or ""
    if args.abstract_file:
        try:
            abstract = Path(args.abstract_file).read_text(encoding="utf-8")
        except OSError as exc:
            fail(2, f"读摘要失败：{exc}")
    abstract = re.sub(r"\s+", " ", abstract).strip()
    if not (50 <= len(abstract) <= 5000):
        fail(2, f"abstract 需 50–5000 字符，当前 {len(abstract)}")

    # 表单没有 source_url/source_note 字段 ⇒ 拼进 comments 做溯源（<=200）
    notes = [x for x in (args.comments, args.source_note) if x]
    if args.source_url:
        notes.append(f"原文 {args.source_url}")
    comments = "；".join(notes)
    if len(comments) > 200:
        print(f"[WARN] comments 超 200 字符，已截断：{comments[:100]}…")
        comments = comments[:200]

    submitter = args.submitter_name or args.authors.split(",")[0].strip()
    return abstract, comments, submitter



def main():
    args = build_parser().parse_args()
    try:
        import requests
    except ImportError:
        fail(2, "缺少依赖：pip install requests")

    pdf = Path(args.pdf)
    if not pdf.is_file():
        fail(2, f"PDF 不存在：{pdf}")

    abstract, comments, submitter = preflight(args, pdf)
    pages = pdf_page_count(pdf)

    print(f"[INFO] PDF  : {pdf}  {pdf.stat().st_size} bytes  页数={pages or '未知'}")
    print(f"[INFO] 标题 : {args.title}")
    print(f"[INFO] 分类 : {args.category}   许可: {args.license}")
    print(f"[INFO] 备注 : {comments or '(空)'}")
    if pages and str(pages) not in comments:
        print(f"[WARN] 备注里没有页数 {pages}，摘要页会与 PDF 不一致（见 SKILL §6.3）")

    if args.dry_run:
        print("[OK] dry-run 通过，未提交")
        return 0

    password = args.password or os.environ.get("XIANLUN_PASSWORD")
    if not password:
        password = getpass.getpass(f"先论空间口令（{args.email}）：")

    s = requests.Session()
    s.headers["User-Agent"] = "cline-skill/xianlun-paper-translate-upload"

    # 1–2) 登录：先取登录页（若有 _csrf 就带上），再 POST
    try:
        token = get_csrf(s, f"{args.base}/login")
    except RuntimeError as exc:
        fail(3, str(exc))
    login_form = {"email": args.email, "password": password, "website": ""}
    if token:
        login_form["_csrf"] = token

    r = s.post(f"{args.base}/login", data=login_form, timeout=30)
    if r.status_code >= 400:
        fail(3, f"登录 HTTP {r.status_code}")
    if "/login" in r.url:
        hints = ERR_RE.findall(r.text)
        fail(3, "登录失败（口令错误或账号不存在），页面仍停在 /login；"
                f"提示：{' | '.join(hints[:3]) or '无'}")

    # 3) 取 /submit 的 _csrf —— 这一页**必须**有，没有说明登录态没生效
    try:
        token = get_csrf(s, f"{args.base}/submit")
    except RuntimeError as exc:
        fail(4, str(exc))
    if not token:
        fail(4, "/submit 页面没有 _csrf（登录态可能已失效，或站点结构变了）")


    # 4) 提交（PDF 本身，不是 ZIP）
    form = {
        "_csrf": token, "website": "",
        "identifier": args.identifier,
        "title": args.title, "authors": args.authors, "affiliation": args.affiliation,
        "category": args.category, "crosslist": args.crosslist,
        "abstract": abstract, "keywords": args.keywords, "comments": comments,
        "license": args.license, "submitter_name": submitter,
        "submitter_email": args.email, "agree": "yes",
    }
    try:
        with pdf.open("rb") as fh:
            r = s.post(
                f"{args.base}/submit",
                data=form,
                files={"pdf": (pdf.name, fh, "application/pdf")},
                timeout=180,
            )
    except requests.RequestException as exc:
        fail(4, f"提交异常：{exc}")

    if r.status_code >= 400 or "/submit" in r.url:
        hints = ERR_RE.findall(r.text)
        fail(4, f"提交未通过（HTTP {r.status_code}）；提示：{' | '.join(hints[:5]) or '无'}")

    # 5) 解析新条目编号
    m = re.search(r"/abs/([A-Za-z0-9][A-Za-z0-9._-]*)", r.url) or ID_RE.search(r.text)
    if not m:
        print("[WARN] 未解析到 /abs/<id>，请手工到站点确认后跑 §7 验证")
        return 5
    ident = m.group(1)

    # 6) 立刻验证
    abs_url = f"{args.base}/abs/{ident}"
    ok_abs = s.get(abs_url, timeout=30).status_code == 200
    rpdf = s.get(f"{args.base}/pdf/{ident}", timeout=180)
    ok_pdf = rpdf.status_code == 200
    got = len(rpdf.content)
    same = got == pdf.stat().st_size

    print(f"[OK]   identifier : {ident}")
    print(f"[{'OK' if ok_abs else 'FAIL'}]   /abs      : {abs_url}")
    print(f"[{'OK' if ok_pdf else 'FAIL'}]   /pdf      : {got} bytes（本地 {pdf.stat().st_size}）")
    print(f"[{'OK' if same else 'FAIL'}]   体积一致")
    if not (ok_abs and ok_pdf and same):
        return 5
    print("[DONE] 上传并验证通过。请再人工目视第 1/2/3 页。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

