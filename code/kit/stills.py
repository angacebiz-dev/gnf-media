import json,sys,subprocess,os,glob
from PIL import Image
s=sys.argv[1]; b=json.load(open(f'sh/{s}/beats.json')); ts=[0.2]+[round(x['t']+1.5,2) for x in b[1:]]+[round(b[-1]['end']-.3,2)]
os.makedirs(f'sh/{s}/chk',exist_ok=True)
for f in glob.glob(f'sh/{s}/chk/*'): os.remove(f)
subprocess.run(['python3','doc_short.py','--frames',','.join(map(str,ts))],env={**os.environ,'DOC':f'sh/{s}'},check=True)
fs=sorted(glob.glob(f'sh/{s}/chk/f_*.jpg')); W,H=270,480; c=10; r=(len(fs)+c-1)//c; sh=Image.new('RGB',(W*c,H*r))
for k,f in enumerate(fs): sh.paste(Image.open(f).resize((W,H)),((k%c)*W,(k//c)*H))
sh.save(f'/tmp/st_{s}.jpg',quality=88)
