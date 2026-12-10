import pathlib,json,re,sys,configparser
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from build import norm,read
p=pathlib.Path(sys.argv[1]);lang=p/'data/zh-TW'
s=read(lang/'map-info.txt')
db={m[1]:m[2] for m in re.finditer(r'(?m)^\[([^\]\n]+)\][^\n]*\n(?:[^\n]+\n){0,4}?ID\s*=\s*(\d+)',s)}
for text,id in [('區域含有許多圖騰','077'),('怪物的技能附加 2 次連鎖','050'),('怪物攻擊擊中時造成癱瘓','057'),('增加怪物 100% 範圍效果','026'),('玩家不能回復生命、魔力和能量護盾','003')]:
 assert db.get(norm(text))==id,(text,db.get(norm(text)))
r=json.loads(read(p/'zhTW-coverage.json'))
assert r['matched']+r['unmatched']==201
assert '被殺死了' in read(lang/'client.txt')
assert '輿圖掉落物:' in read(lang/'client.txt')
assert 'log mods from map-info panel=1' in read(p/'ini/map tracker.ini')
assert len(re.findall(r'(?m)^text\s*=.*$',read(p/'data/english/map-info.txt')))==202
print('PASS: sample mod IDs, coverage, death token, map stats, tracker configuration')
