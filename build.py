#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,gzip,io,sys,tempfile,subprocess,shutil
R=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def check(ok,message):
 if not ok:raise ValueError(message)
def main():
 lock=json.loads((R/'source-lock.json').read_text());parts=[]
 check(len(lock['parts'])==13,'part count')
 for i,p in enumerate(lock['parts']):
  check(p['path']==f'source/polish-{i:02d}.gz.part','part path');b=(R/p['path']).read_bytes();check(len(b)==p['bytes'] and H(b)==p['sha256'],'part integrity');parts.append(b)
 b=b''.join(parts);check(len(b)==lock['source_bytes']==19354302 and H(b)==lock['source_sha256']=='dd86876e695c501da47931bd949b3609c2e4093ac3178b111d80e39b0e90a4fd','source integrity')
 with gzip.GzipFile(fileobj=io.BytesIO(b)) as f:raw=f.read(43438334)
 check(len(raw)==lock['raw_bytes']==43438333 and H(raw)==lock['raw_sha256']=='1964ad2db739670df82ec219ba3db3d966bef2a1f4bfc44b2f4ba846366ab043','raw integrity')
 with tempfile.TemporaryDirectory(prefix='atlantis-build-') as d:
  t=Path(d);(t/'baseline.html').write_bytes(raw);shutil.copyfile(R/'resource-final/build.py',t/'build.py');subprocess.run([sys.executable,str(t/'build.py'),str(t/'baseline.html')],check=True);subprocess.run([sys.executable,str(R/'build-mobile.py'),str(t/'project'),str(R/'dist')],check=True)
if __name__=='__main__':main()
