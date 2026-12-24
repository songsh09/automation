#!/usr/bin/env python3
"""커밋 기록 합치기: 같은 날(한국 시간), 같은 최상위 폴더를 고친 연속된 커밋을 하나로 묶는다.

각 묶음은 마지막 커밋의 파일 상태(tree)를 그대로 쓰므로 충돌이 없고 최종 파일도 바뀌지 않는다.
기본은 미리보기. --apply에 미리보기 때의 최신 커밋 주소를 넣어야 실제로 바꾼다.
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
TRAILER = re.compile(r"^(co-authored-by|signed-off-by):", re.I)


class Stop(Exception):
    pass


def git(*args, data=None, env=None):
    r = subprocess.run(["git", *args], input=data, capture_output=True,
                       env={**os.environ, **(env or {})})
    if r.returncode:
        raise Stop(f"git {args[0]} 실패: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def text(*args):
    return git(*args).decode("utf-8", "replace").strip()


def load(sha):
    raw = git("show", "-s", "--encoding=UTF-8",
              "--format=%T%x00%an%x00%ae%x00%ad%x00%cn%x00%ce%x00%cd%x00%B",
              "--date=raw", sha).decode("utf-8", "replace")
    tree, an, ae, ad, cn, ce, cd, body = raw.split("\0", 7)
    return dict(sha=sha, tree=tree, an=an, ae=ae, ad=ad, cn=cn, ce=ce, cd=cd,
                body=body.strip("\n"),
                day=datetime.fromtimestamp(int(ad.split()[0]), KST).strftime("%Y-%m-%d"))


def folders(sha, parent):
    base = parent or text("hash-object", "-t", "tree", "/dev/null")
    out = git("diff-tree", "-r", "--no-renames", "--name-only", "-z", base, sha)
    names = [n.decode("utf-8", "replace") for n in out.split(b"\0") if n]
    return frozenset(n.split("/", 1)[0] if "/" in n else "" for n in names)


def label(keys):
    return ", ".join(sorted(k or "루트" for k in keys)) or "변경 없음"


def message(group):
    if len(group) == 1:
        return group[0]["body"] + "\n"
    subjects, lines, trailers = [], [], []
    for c in group:
        rows = c["body"].split("\n")
        subject = rows[0].strip() or "(메시지 없음)"
        subjects.append(subject)
        lines.append(f"- {subject}")
        for row in rows[1:]:
            if TRAILER.match(row):
                if row.strip() not in trailers:
                    trailers.append(row.strip())
            elif row.strip():
                lines.append("  " + row.rstrip())
    keys = frozenset().union(*(c["keys"] for c in group))
    title = f"{label(keys)}: {subjects[-1]} 외 {len(group) - 1}개"
    return "\n".join([title, "", *lines] + (["", *trailers] if trailers else [])) + "\n"


def plan(head, recent, before):
    """(그대로 둘 부모 커밋, 묶음 목록)을 돌려준다."""
    shas = text("rev-list", "--first-parent", "--reverse", head).split()
    commits = []
    for i, sha in enumerate(shas):
        c = load(sha)
        c["keys"] = folders(sha, shas[i - 1] if i else None)
        c["target"] = ((not recent or i >= len(shas) - recent)
                       and (not before or c["day"] < before))
        commits.append(c)
    groups = []
    for c in commits:
        last = groups[-1][-1] if groups else None
        if (last and c["target"] and last["target"] and c["day"] == last["day"]
                and c["keys"] == last["keys"]):
            groups[-1].append(c)
        else:
            groups.append([c])
    # 앞쪽의 바뀌지 않는 커밋은 원래 주소 그대로 둔다
    base = None
    while groups and len(groups[0]) == 1:
        base = groups.pop(0)[0]["sha"]
    return len(commits), base, groups


def rebuild(base, groups):
    parent = base
    for g in groups:
        c = g[-1]
        env = {"GIT_AUTHOR_NAME": c["an"], "GIT_AUTHOR_EMAIL": c["ae"], "GIT_AUTHOR_DATE": c["ad"],
               "GIT_COMMITTER_NAME": c["cn"], "GIT_COMMITTER_EMAIL": c["ce"],
               "GIT_COMMITTER_DATE": c["cd"]}
        args = ["commit-tree", c["tree"]] + (["-p", parent] if parent else [])
        parent = git(*args, data=message(g).encode(), env=env).decode().strip()
    return parent


def report(repo, branch, head, total, groups, done, hide):
    after = total - sum(len(g) - 1 for g in groups)
    out = [f"## {repo} ({branch}) 커밋 합치기 {'완료' if done else '미리보기'}", "",
           f"커밋 {total}개 → {after}개", ""]
    if not done:
        out += [f"적용하려면 `apply`에 이 값을 넣기: `{head}`", ""]
    if hide:
        out += ["비공개 저장소라 커밋 제목·폴더는 가림 (이 실행 기록은 공개)", ""]
    for g in reversed([g for g in groups if len(g) > 1]):
        if hide:
            out.append(f"- **{g[-1]['day']}** {len(g)}개 → 1개 ({g[0]['sha'][:7]}..{g[-1]['sha'][:7]})")
            continue
        out.append(f"- **{g[-1]['day']}** {message(g).splitlines()[0]}")
        out += [f"  - {c['sha'][:7]} {c['body'].splitlines()[0] if c['body'] else ''}" for c in g]
    return "\n".join(out) + "\n"


def show(s):
    print(s)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        if len(s.encode()) > 900_000:  # 요약은 1MB까지만 가능
            s = s.encode()[:900_000].decode("utf-8", "ignore") + "\n\n(길어서 잘림, 전체는 실행 로그에)\n"
        with open(path, "a", encoding="utf-8") as f:
            f.write(s)


def run(a):
    if a.before:
        try:
            a.before = datetime.strptime(a.before, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            raise Stop("before는 2026-12-01 같은 날짜여야 함")
    if a.recent < 0:
        raise Stop("recent는 0 이상의 숫자여야 함")
    if text("rev-parse", "--is-shallow-repository") == "true":
        raise Stop("전체 기록을 받지 않은 저장소라 멈춤")
    branch = a.branch or text("symbolic-ref", "--short", "HEAD")
    head = text("rev-parse", "--verify", f"refs/remotes/origin/{branch}")
    if a.apply and a.apply != head:
        raise Stop(f"미리보기 뒤에 새 커밋이 생김(지금 {head}). 미리보기를 다시 하기")

    total, base, groups = plan(head, a.recent, a.before)
    if not groups:
        show(f"## {a.repo} ({branch})\n\n합칠 커밋이 없음 (커밋 {total}개)\n")
        return
    if not a.apply:
        show(report(a.repo, branch, head, total, groups, False, a.hide))
        return

    new = rebuild(base, groups)
    if (text("rev-parse", f"{new}^{{tree}}") != text("rev-parse", f"{head}^{{tree}}")
            or git("diff", "--name-only", head, new)):
        raise Stop("정리 전후 파일이 달라서 멈춤 (아무것도 안 바꿈)")

    backup = "backup/before-squash-" + datetime.now(KST).strftime("%Y%m%d-%H%M%S")
    git("push", "origin", f"{head}:refs/heads/{backup}")
    try:
        git("push", f"--force-with-lease=refs/heads/{branch}:{head}",
            "origin", f"{new}:refs/heads/{branch}")
    except Stop as e:
        hint = " → 토큰에 workflow 권한도 켜야 함" if "workflow" in str(e) else ""
        raise Stop(f"{e}{hint} (기록은 그대로, 백업 브랜치 {backup}만 생김)")
    show(report(a.repo, branch, head, total, groups, True, a.hide)
         + f"\n원래 기록: `{backup}` 브랜치 (`{head}`)\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default="")
    p.add_argument("--branch", default="")
    p.add_argument("--recent", type=int, default=0)
    p.add_argument("--before", default="")
    p.add_argument("--apply", default="")
    p.add_argument("--hide", action="store_true", help="커밋 제목·폴더를 출력하지 않음")
    try:
        run(p.parse_args())
    except Stop as e:
        print("::error::" + str(e).replace("\n", " "))
        sys.exit(1)
