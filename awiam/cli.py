"""awiam CLI. Exit codes: 0 resolved/ok, 1 refused, 2 could not judge."""

from __future__ import annotations

import argparse
import sys

from .directory import Directory, DirectoryUnreadableError, Subject
from .sessions import Sessions


def _normalize_argv(argv: list[str]) -> list[str]:
    """Insert `--` before positional tokens/ids starting with `-` so argparse
    never misparses urlsafe tokens (e.g. `secrets.token_urlsafe`) as flags."""
    out = list(argv)
    i = 0
    n = len(out)
    while i < n:
        tok = out[i]
        if tok in ("--", "-h", "--help"):
            return out
        if tok == "--store":
            i += 2
            continue
        if tok.startswith("--store="):
            i += 1
            continue
        if tok.startswith("-"):
            return out
        if tok in ("resolve", "revoke", "deactivate", "issue"):
            rest = out[i + 1:]
            if rest and rest[0] not in ("--", "-h", "--help") and rest[0].startswith("-"):
                return out[:i + 1] + ["--"] + rest
        elif tok == "add":
            rest = out[i + 1:]
            opts: list[str] = []
            pos: list[str] = []
            j = 0
            while j < len(rest):
                rt = rest[j]
                if rt == "--":
                    pos.extend(rest[j + 1:])
                    return out[:i + 1] + opts + ["--"] + pos
                if rt in ("-h", "--help"):
                    return out
                if rt == "--email" and j + 1 < len(rest):
                    opts.extend([rt, rest[j + 1]])
                    j += 2
                    continue
                if rt.startswith("--email="):
                    opts.append(rt)
                    j += 1
                    continue
                pos.append(rt)
                j += 1
            if pos and pos[0].startswith("-"):
                return out[:i + 1] + opts + ["--"] + pos
        return out
    return out


def main(argv: list[str] | None = None) -> int:
    # GENERATED doctor intercept (gen_aw_doctor.py) -- do not edit
    _dv = locals().get("argv")
    if (_dv if _dv is not None else __import__("sys").argv[1:])[:1] == ["doctor"]:
        from ._doctor import report
        return report()
    # GENERATED repo-state intercept (gen_aw_doctor.py) -- do not edit
    try:
        from awgit import state as _aw_state
    except Exception:
        _aw_state = None
    if _aw_state is not None:
        _sv = locals().get("argv")
        if _aw_state.cli_banner(_sv if _sv is not None else __import__("sys").argv[1:]):
            return 0
    ap = argparse.ArgumentParser(prog="awiam", description=__doc__)
    ap.add_argument("--store", default="iam.json")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("id")
    a.add_argument("--email", default="")
    sub.add_parser("list")
    d = sub.add_parser("deactivate")
    d.add_argument("id")
    i = sub.add_parser("issue")
    i.add_argument("id")
    r = sub.add_parser("resolve")
    r.add_argument("token")
    v = sub.add_parser("revoke")
    v.add_argument("token")

    raw_argv = list(sys.argv[1:] if argv is None else argv)
    args = ap.parse_args(_normalize_argv(raw_argv))
    directory = Directory(args.store)
    try:
        if args.cmd == "add":
            directory.put(Subject(id=args.id, email=args.email))
            print(args.id)
            return 0
        if args.cmd == "list":
            for s in directory.list():
                print(f"{s.id}\t{'active' if s.active else 'DISABLED'}\t{s.email}")
            return 0
        if args.cmd == "deactivate":
            ok = directory.deactivate(args.id)
            print("deactivated + sessions dropped" if ok else "no such subject")
            return 0 if ok else 1
        if args.cmd == "issue":
            tok = Sessions(directory).issue(args.id)
            if tok is None:
                print("refused: no such subject, or it is deactivated", file=sys.stderr)
                return 1
            print(tok)
            return 0
        if args.cmd == "resolve":
            res = Sessions(directory).resolve(args.token)
            print(f"{'OK' if res.ok else 'REFUSED'}: {res.reason}"
                  + (f" ({res.subject_id})" if res.subject_id else ""))
            return 0 if res.ok else 1
        if args.cmd == "revoke":
            print("revoked" if Sessions(directory).revoke(args.token) else "unknown token")
            return 0
    except DirectoryUnreadableError as exc:
        # Not a refusal. A refusal is a decision; this is the absence of one.
        print(f"DEAD: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
