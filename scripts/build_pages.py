#!/usr/bin/env python3
"""Export only the public login shell; never include app, content or credentials."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
PUBLIC_FILES=('index.html','web/login.css','web/login.js')
def build(destination):
 destination=Path(destination)
 if destination.resolve() in (ROOT,ROOT/'web',ROOT/'assets',ROOT/'.local',ROOT/'data'):raise ValueError('Cannot publish into source directories')
 destination.mkdir(parents=True,exist_ok=True)
 # Refuse unexpected files instead of ever bundling them into the public output.
 allowed=set(PUBLIC_FILES)|{'.nojekyll'}
 existing={p.relative_to(destination).as_posix() for p in destination.rglob('*') if p.is_file()}
 if existing-allowed:raise ValueError('Output contains unexpected files; use a clean output directory')
 for name in PUBLIC_FILES:
  target=destination/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
 (destination/'.nojekyll').write_text('')
 return sorted(allowed)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'dist');args=p.parse_args()
 print('Public login files: '+', '.join(build(args.output)))
