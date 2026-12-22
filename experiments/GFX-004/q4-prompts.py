"""Output the six ordered requests for one server process. Supply the server model alias."""
import json,sys
stack=dict(G9_Q6_FUSE=1,G9_R3_MOE=3,G9_R5_ROUTER=1,G9_R6_HC=1,G9_R8_FUSE=1,G9_R9_VER=1)
flags={'stock':{},'off':{},'pack':dict(G9_R11_PACK=1),'stack':stack,'all':dict(stack,G9_R11_PACK=1)}
def payload(model,label,n,lp,deep):
 text=label+'\n'+('This shelf has copper, steel and brass.\n'*151 if deep else '')
 text+='Implement an immutable calendar in Python with monthly and weekly views and event recurrence. Include full working code, examples and a unit test suite.'
 b=dict(model=model,messages=[dict(role='user',content=text)],max_tokens=n,temperature=0,seed=42)
 if lp:b.update(logprobs=True,top_logprobs=3)
 return b
if __name__=='__main__':
 for label,n,lp,deep in [('warm',96,False,False),('audit',96,True,False),('longaudit',96,True,True),('code1',512,False,False),('code2',512,False,False),('longcode',512,False,True)]:
  print(json.dumps(payload(sys.argv[1],label,n,lp,deep)))
