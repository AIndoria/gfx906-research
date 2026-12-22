"""Offline evidence checks. Only local files, Python 3.11+, no weights, no network."""
import csv
from pathlib import Path as P
root=P(__file__).resolve().parent
def content(f):return (root/f).read_text()
def data(f):return list(csv.DictReader(content(f+'.csv').splitlines()))
def q4():
 rows=data('qwen')
 foo=[r for r in rows if r['predicted_n']=='512']
 gold={}
 assert len(rows)==54 and len(foo)==27
 for r in rows:
  x=tuple(r[k] for k in ['content','finish','tokens','probs','prompt_n','cache_n','predicted_n'])
  assert x==gold.setdefault(r['label'],x) and r['text_eq']=='True' and r['finish']=='length'
  assert ('audit' in r['label'])==(len(r['probs'])==len(r['tokens'])==64)
 assert len(gold)==6
 print('Q4 server decode, weighted by decode time')
 def speed(seq):
  return 1000*sum(int(i['predicted_n']) for i in seq)/sum(float(i['predicted_ms']) for i in seq)
 a={}
 for mode in ['stock','off','stack','pack','all']:
  sub=[r for r in foo if r['arm']==mode]
  assert len(sub)==(3 if mode=='off' else 6)
  a[mode]=speed(sub)
  print(mode,*(round(speed([r for r in sub if r['order']==i]),3) for i in sorted(set(r['order'] for r in sub))), 'combined',round(a[mode],3), 'delta %',round(100*(a[mode]/a['stock']-1),3))
 for mode in ['stock','all']:
  v=content(mode+'-kld.out')
  assert '0.016149' in v and '2040' in v
  assert 'check-n: 0 of ' in content(mode+'-check.out')
 a=data('residency')
 assert len(a)==9 and all(0<int(r['after_read'])<int(r['total_pages']) for r in a)
 print('Warning: partial host residency across all launches')
 assert all((r['name'].startswith(('all','pack')))==(int(r['repacked_bytes'])==21390950400) for r in a)
def pairs():
 rows=data('paired')
 assert len(rows)==36
 for label in ('code1','code2','team3'):
  assert len(set(v['message_digest'] for v in rows if v['request']==label))==1
  print(label,'message variants',len(set(v['message_digest'] for v in rows if v['request']==label)))
 assert all(int(r['major'])==0 for r in rows if r['iteration']=='1')
 for test in ('solo','duo'):
  for m in ['stock','pack','all']:
   x=[r for r in rows if r['test']==test and r['mode']==m and r['iteration']=='1']
   n=sum(int(r['n'])for r in x)
   print(test,m,'aggregate',round(n/sum({i['run']:float(i['group_s']) for i in x}.values()),2),'per writer decode', round(n*1000/sum(float(i['ms']) for i in x),2))
  for order in range(6):
   sub=[r for r in rows if int(r['order'])==order and r['test']==test]
   assert len(sub)==(2 if test=='solo' else 4)
   x=[r for r in sub if r['iteration']=='1']
   assert all(r['n']=='512' for r in sub)
   print(x[0]['run'],test,'major faults',sub[0]['major'],x[0]['major'],'cached',[r['cached']for r in x], 'elapsed',round(float(x[0]['group_s']),4), 'end-to-end',round(len(x)*512/float(x[0]['group_s']),2),'tok/s')

if __name__=='__main__':
 q4()
 pairs()
 for mode in ('stock','all'):
  assert 'KLD GATE FAIL' in content(mode+'-kld.out')
 print('Both external KLD checks failed as reported.')
