"""Install the code formatting tools of the project, and run them.

The tools live in /tools/dir (relative to the root dir of the project; env/local/tools):

- `venv/` (git-ignored) is a virtualenv with black, and with node and npm (through
  nodeenv), at the versions in /tools.
- `package.json` and its lock file pin prettier. `node_modules/` (git-ignored) holds
  the local install of it.

`install` replaces the virtualenv and node_modules, so that the versions always match
the config and the lock file. Every dev who runs `install` gets the same tool versions.

`format` runs black or prettier on a service.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

from jazzoo import CommandFailedError
from jazzoo import get_config as get
from jazzoo import run


def _tools_dir(root_dir):
    return Path(root_dir) / get("/tools/dir")


def install(root_dir):
    tools_dir = _tools_dir(root_dir)
    venv_dir = tools_dir / "venv"
    bin_dir = venv_dir / "bin"
    python = str(bin_dir / "python")
    for path in (venv_dir, tools_dir / "node_modules"):
        if path.exists():
            shutil.rmtree(path)

    run(["uv", "venv", str(venv_dir)], echo=True)
    run(
        [
            "uv",
            "pip",
            "install",
            f"--python={python}",
            f"black=={get('/tools/black')}",
            f"nodeenv=={get('/tools/nodeenv')}",
        ],
        echo=True,
    )
    # nodeenv adds node and npm to the virtualenv (it finds it through VIRTUAL_ENV)
    run(
        [
            str(bin_dir / "nodeenv"),
            "--python-virtualenv",
            "--prebuilt",
            f"--node={get('/tools/node')}",
        ],
        env=dict(VIRTUAL_ENV=str(venv_dir)),
        echo=True,
    )
    # npm ci installs exactly what the lock file says (npm install creates the lock file)
    command = "ci" if (tools_dir / "package-lock.json").exists() else "install"
    run(
        [str(bin_dir / "npm"), command],
        cwd=str(tools_dir),
        env=_env(tools_dir),
        echo=True,
    )


def _env(tools_dir):
    # prettier is a node script, so node must be on the PATH
    return dict(PATH=f"{tools_dir / 'venv/bin'}{os.pathsep}{os.environ['PATH']}")


def format_code(root_dir, tool, service_dir):
    tools_dir = _tools_dir(root_dir)
    executable = (
        tools_dir / ("venv/bin/black" if tool == "black" else "node_modules/.bin/prettier")
    )
    if not executable.exists():
        sys.exit(f"{tool} is not installed: run `jaz tools.install`")

    cwd = Path(root_dir) / service_dir
    if tool == "black":
        args = ["."]
    else:
        args = ["--write", *[x for x in ("src", "tests") if (cwd / x).is_dir()]]
    run([str(executable), *args], cwd=str(cwd), env=_env(tools_dir), echo=True)


def _args():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="action", required=True)

    install_parser = subparsers.add_parser("install")
    install_parser.add_argument("--root-dir", required=True)

    format_parser = subparsers.add_parser("format")
    format_parser.add_argument("--root-dir", required=True)
    format_parser.add_argument("--tool", required=True, choices=["black", "prettier"])
    format_parser.add_argument("--service-dir", required=True)

    return parser.parse_args()


if __name__ == "__main__":
    args = _args()
    try:
        if args.action == "install":
            install(args.root_dir)
        elif args.action == "format":
            format_code(args.root_dir, args.tool, args.service_dir)
    except CommandFailedError as e:
        # The tool has already printed its error
        sys.exit(e.result.returncode)
