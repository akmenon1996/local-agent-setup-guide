#!/usr/bin/env python3
"""Create a blank private vault without overwriting existing notes."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def initialize(target=None):
    target=Path(target or os.environ.get('SECOND_BRAIN_VAULT',str(ROOT/'vault'))).expanduser().resolve()
    for folder in ['raw','wiki/projects','wiki/topics','memory/preferences','memory/handoffs','memory/corrections','output']:
        (target/folder).mkdir(parents=True,exist_ok=True)
    for source in (ROOT/'templates/vault').rglob('*.md'):
        dest=target/source.relative_to(ROOT/'templates/vault');dest.parent.mkdir(parents=True,exist_ok=True)
        try:
            with dest.open('x') as f:f.write(source.read_text())
        except FileExistsError:pass
    return target
if __name__=='__main__':print('Vault ready:',initialize())
