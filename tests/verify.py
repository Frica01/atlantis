from pathlib import Path
import hashlib,json,subprocess,re,threading,http.server,functools,urllib.request,urllib.parse,tempfile,shutil
R=Path(__file__).resolve().parents[1];D=R/'dist';M=json.loads((D/'release.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest()
assert len(M['files'])==63 and len(M['required'])==59
assert all(not p.endswith('.wav') for p in M['required'])
assert len(set(M['logical'].values()))==63
for p,h in M['files'].items():
 b=(D/p).read_bytes();assert H(b)==h and p.split('/')[1]==h
 if p.endswith('.js'):subprocess.run(['node','--check',str(D/p)],check=True)
subprocess.run(['node','--check',str(D/'sw.js')],check=True)
for f in re.findall(r'(?:src|href)="(assets/[^\"]+)"',(D/'index.html').read_text()):assert f in M['files']
url='https://example.test/atlantis/'+M['logical']['manifest.webmanifest'];p=json.loads((D/M['logical']['manifest.webmanifest']).read_text());assert all(urllib.parse.urljoin(url,p[k])=='https://example.test/atlantis/' for k in ['id','scope','start_url']);assert all(urllib.parse.urljoin(url,i['src']).split('/atlantis/')[1] in M['files'] for i in p['icons'])
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
with tempfile.TemporaryDirectory() as tmp:
 shutil.copytree(D,Path(tmp)/'atlantis');s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=tmp));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
 try:
  root=f'http://127.0.0.1:{s.server_port}/atlantis/'
  for path,h in M['files'].items():
   with urllib.request.urlopen(root+path,timeout=10) as r:assert H(r.read())==h
  with urllib.request.urlopen(root) as r:assert M['release'].encode() in r.read()
  with urllib.request.urlopen(root+'sw.js') as r:assert r.read()==(D/'sw.js').read_bytes()
 finally:s.shutdown();s.server_close()
print('63 HTTP asset hashes, JS syntax, subpath, manifest scope: PASS')
