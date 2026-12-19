from pathlib import Path
from urllib.request import urlopen
import shutil,os,time
for split in ('test','train','dev'):
    path=Path(split+'.parquet')
    if path.exists():continue
    for repo in ['princeton-nlp/SWE-bench','SWE-bench/SWE-bench']:
        url=f'https://huggingface.co/datasets/{repo}/resolve/main/data/{split}-00000-of-00001.parquet?download=true'
        try:
            with urlopen(url,timeout=100) as r, path.with_suffix('.tmp').open('wb') as out:
                shutil.copyfileobj(r,out)
            assert path.with_suffix('.tmp').read_bytes()[:4]==b'PAR1'
            os.replace(path.with_suffix('.tmp'),path)
            print(split,path.stat().st_size,flush=True)
            break
        except Exception as e:print(split,str(e)[:120],flush=True)
    else:print('download failed',split)
