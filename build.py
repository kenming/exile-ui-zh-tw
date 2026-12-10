import pathlib, json, re, shutil, subprocess, argparse, collections
ROOT=pathlib.Path(__file__).resolve().parent
PIN='31fd5da391e34dee8bbdbf144ab09895e4a166cb'
def read(p):return p.read_text(encoding='utf-8-sig')
def write(p,s):p.write_text(s,encoding='utf-8-sig')
def load(p):return json.loads(read(p))
def norm(s):
 s=re.sub(r'\{\d+(?::[^}]*)?\}', '#',s)
 return ''.join(c.lower() for c in s if c.isalpha())
def localized(text, translations):
 def substitute(m):
  value=translations.get(m[2],m[4])
  if isinstance(value,dict):value=value.get(m[4],m[4])
  return m[1]+m[2]+m[3]+'"'+value+'"'+m[5]
 return re.sub(r'(?m)^([ \t]*)([\w -]+?)([ \t]*=[ \t]*)"([^"\r\n]*)"([^\r\n]*)$',substitute,text)
def build(upstream, data, corpus_path, output, french_slot=False, rf_preset=False):
 if output.exists():raise ValueError('Output exists; choose a new directory.')
 if subprocess.check_output(['git','-C',str(upstream),'rev-parse','HEAD'],text=True).strip()!=PIN:raise ValueError('Upstream commit mismatch')
 if subprocess.check_output(['git','-C',str(upstream),'status','--porcelain','--untracked-files=no'],text=True).strip():raise ValueError('Upstream tracked files modified')
 # use git archive to exclude all user files, caches and logs
 import tempfile,zipfile
 with tempfile.TemporaryDirectory() as t:
  archive=pathlib.Path(t)/'source.zip'
  subprocess.run(['git','-C',str(upstream),'archive','--format=zip','-o',str(archive),PIN],check=True)
  with zipfile.ZipFile(archive) as z:z.extractall(output)
 for patch in sorted((ROOT/'patches').glob('*.patch')):
  subprocess.run(['git','apply','--check','--ignore-space-change',str(patch)],cwd=output,check=True)
  subprocess.run(['git','apply','--ignore-space-change',str(patch)],cwd=output,check=True)
 lang=output/'data'/'zh-TW';lang.mkdir()
 if french_slot:(lang/'force-client.flag').touch()
 for file,loc in [('UI.txt','ui-core.json'),('client.txt','client-core.json')]:
  write(lang/file,localized(read(output/'data'/'english'/file),load(ROOT/'locales'/loc)))
 sources=[collections.defaultdict(set) for _ in range(5)]
 def add(d,e,z):
  if isinstance(e,str) and isinstance(z,str) and norm(e) and norm(z) and '\n' not in z and '\\n' not in z:d[norm(e)].add(z)
 for e in load(data/'regex_poe1.json')['pages'][0]['entries']:
  if len(e['en'])==len(e['zh']):
   for a,b in zip(e['en'],e['zh']):add(sources[0],a,b)
 if corpus_path:
  for e in load(corpus_path)['mods']:
   if len(e['en'])==len(e['zh_tw']):
    for a,b in zip(e['en'],e['zh_tw']):add(sources[1],a,b)
 for a,b in load(data/'poe1'/'zh-rTW'/'stats.json')['entries'].items():add(sources[2],a,b)
 ggpk=data/'poe1'/'zh-rTW'
 if (ggpk/'ggpk_full.json').exists():
  for a,b in load(ggpk/'ggpk_full.json')['entries'].items():add(sources[3],a,b)
 if (ggpk/'ggpk_groups.json').exists():
  groups=load(ggpk/'ggpk_groups.json')
  for category in ('stats','texts'):
   for e in groups.get(category,{}).values():
    if not isinstance(e,dict):continue
    a=e.get('en'); b=e.get('zh')
    if isinstance(a,list) and isinstance(b,str) and len(a)==1:add(sources[4],a[0],b)

 def match(p):
  for d in sources:
   opts={norm(z):z for z in sorted(d.get(norm(p),set()))}
   if len(opts)==1:return next(iter(opts.values()))
   if len(opts)>1:return None
  return None
 labels=load(ROOT/'locales'/'map-labels.json')
 raw=read(output/'data'/'english'/'map-info.txt')
 out=[];matched=[];missing=[];seen=set()
 for b in re.split(r'(?m)(?=^\[)',raw):
  m=re.match(r'\[([^\]\r\n]+)\]',b);i=re.search(r'(?im)^ID\s*=\s*(\d+)',b)
  b=re.sub(r'(?m)^(text[ \t]*=[ \t]*)([^\n]+)',lambda m:m[1]+labels[m[2]],b)
  out.append(b)
  if not m or not i or i[1]=='000':continue
  zs=[match(x) for x in m[1].split('|')]
  if not all(zs):missing.append([i[1],m[1]]);continue
  key='|'.join(norm(z) for z in zs)
  if key in seen:missing.append([i[1],m[1]]);continue
  seen.add(key)
  out.append('['+key+']\n'+re.search(r'(?im)^type\s*=.*$',b)[0]+'\n'+re.search(r'(?im)^text\s*=.*$',b)[0]+'\nID\t=\t'+i[1]+'\n\n')
  matched.append([i[1],m[1]])
 write(lang/'map-info.txt',''.join(out))
 report={'matched':len(matched),'unmatched':len(missing),'missing':missing,'upstream':PIN}
 (output/'zhTW-coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

 # Never modify an existing installation. Provide a standalone initial configuration.
 ini=output/'ini';ini.mkdir(exist_ok=True)
 (ini/'config.ini').write_text('[settings]\nlanguage=zh-TW\n[features]\nenable map-info panel=1\nenable map tracker=1\n',encoding='ascii')
 (ini/'map tracker.ini').write_text('[settings]\nlog mods from map-info panel=1\ntrack league mechanics=0\n',encoding='ascii')
 if rf_preset:
  ranks=load(ROOT/'profiles'/'rf-ssf.json')['ranks']
  (ini/'map info.ini').write_text('[Settings]\n[UI]\n[pinned]\n003=1\n006=1\n007=1\n012=1\n018=1\n'+''.join(f'[{k}]\nrank={v}\nshow=1\n' for k,v in ranks.items()),encoding='ascii')
 print(json.dumps({k:v for k,v in report.items() if k!='missing'}))
 return report
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--upstream',type=pathlib.Path,default=ROOT/'.upstream')
 ap.add_argument('--pobtools-data',type=pathlib.Path,required=True)
 ap.add_argument('--corpus',type=pathlib.Path)
 ap.add_argument('--output',type=pathlib.Path,required=True)
 ap.add_argument('--french-slot',action='store_true')
 ap.add_argument('--rf-preset',action='store_true')
 a=ap.parse_args();build(a.upstream,a.pobtools_data,a.corpus,a.output,a.french_slot,a.rf_preset)
