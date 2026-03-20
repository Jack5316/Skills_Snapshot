#!/usr/bin/env python3
"""
qmd - Quick Markdown Search Python wrapper
Calls the qmd binary installed via Bun
"""

import subprocess
import sys
import os
from typing import List, Optional

def find_qmd() -> Optional[str]:
    """Find qmd binary in PATH"""
    paths = os.environ.get('PATH', '').split(os.pathsep)
    # Add ~/.bun/bin which is where Bun installs global packages
    home = os.path.expanduser('~')
    paths.append(os.path.join(home, '.bun', 'bin'))

    for path in paths:
        qmd_path = os.path.join(path, 'qmd')
        if os.path.exists(qmd_path) and os.access(qmd_path, os.X_OK):
            return qmd_path
    return None

def main():
    qmd_path = find_qmd()
    if not qmd_path:
        print("ERROR: qmd binary not found!", file=sys.stderr)
        print("\nTo install qmd, run:", file=sys.stderr)
        print("  brew install bun", file=sys.stderr)
        print("  bun install -g https://github.com/tobi/qmd", file=sys.stderr)
        print("\nAfter installation, you may need to restart your shell.", file=sys.stderr)
        sys.exit(1)

    # Pass all arguments to qmd
    args = [qmd_path] + sys.argv[1:]
    try:
        result = subprocess.run(args, check=True, capture_output=False)
        sys.exit(result.returncode)
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        sys.exit(130)

if __name__ == "__main__":
    main()
