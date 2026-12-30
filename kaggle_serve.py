"""Kaggle-only vLLM launch options for the kit's published checkpoints."""
import os
import sys
from pathlib import Path

import run


def main():
    base, mounted, cache, dtype, parallel = sys.argv[1:]
    folder = Path(mounted) if mounted else run.snapshot(base, 'bases.json')
    cmd = run.serve_command(base, folder, 8000, cache, 0.8, dtype)
    # The stock launcher sets a minimum of 32 sequences even for small runs.
    cmd[cmd.index('--max-num-seqs') + 1] = str(max(1, int(parallel)))
    cmd.append('--enforce-eager')
    os.environ.update(HF_HUB_OFFLINE='1', VLLM_NO_USAGE_STATS='1')
    print(' '.join(cmd), flush=True)
    os.execvp(cmd[0], cmd)


if __name__ == '__main__':
    main()
