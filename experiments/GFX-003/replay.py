"""Offline evidence checks. Only local files, Python 3.11+, no weights, no network."""
import csv
from pathlib import Path as P
root=P(__file__).resolve().parent
def content(f):return (root/f).read_text()
def data(f):return list(csv.DictReader(content(f+'.csv').splitlines()))
def ink():
 for fmt,m in [('f16','0.003021'),('q8','0.003365')]:
  def stats(v):return content(fmt+v+'.out').split('RESULT positions ')[1]
  assert stats('reference')==stats('optim') and m in stats('optim') and 'KLD GATE PASS' in stats('optim')
 assert 'matched 51214848 float values' in content('optim.out')
 assert 'slot 0 step 2 logit 0:' in content('negative.out')

 print('KLD summaries and cross-build checks passed, including the rejected rounding change.')
def ordered():
 rows=data('speed')
 assert len(rows)==16
 for order in range(4):
  txt=content(f'speed{order}.out')
  assert txt.count('IDENTICAL')==8 and '51214848 float values' in txt
  for row in rows:
   if row['order']==str(order):
    assert 'speed B={writers}: {steps} steps {elapsed} s, {aggregate} tok/s aggregate'.format(**row) in txt
 for width in ('1','2','4','8'):
  x=[float(r['aggregate'])for r in rows if r['writers']==width]
  print('speed',width,*x,'relative',round(100*((x[1]+x[2])/(x[0]+x[3])-1),3),'%')


def daily():
 import json
 checks=json.loads(content('checks.json'))
 for name in ['pf','long','f16prefill']:
  assert checks['stock'+name]==checks['first'+name]
 assert '1152 positions' in checks['stockpf'] and 'PASS' in checks['stockpf']
 assert '0.002946' in checks['stockf16prefill'][0]
 assert 'KLD GATE PASS' in checks['stockf16prefill'][-1]
 rows=data('daily')
 assert len(rows)==24
 for n in ['0','512','8192']:
  for model in ['stock','first','llama.cpp']:
   timed=[r for r in rows if r['build']==model and r['prompt_n']==n and r['run']!='0']
   assert [r['run'] for r in timed]==['1','2']
   print('prompt size',n,model,*(round(float(r['tok_s']),2) for r in timed))
if __name__=='__main__':
 ink()
 ordered()
 daily()
