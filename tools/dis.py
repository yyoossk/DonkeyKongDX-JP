# 逆アセンブル: python3 tools/dis.py ROM バンク:開始:終わり ...  例: roms/v1.gb 7:4403:44e4
# 先に: git clone https://github.com/mattcurrie/mgbdis build/mgbdis
import sys;sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),'build','mgbdis'))
import instruction_set as I
R=open(sys.argv[1],'rb').read()
def dis(bank,a,end):
  out=[]
  while a<end:
    o=a if a<0x4000 else (bank<<14)+(a-0x4000)
    b=R[o]
    if b==0xcb: s=I.cb_instructions[R[o+1]] if hasattr(I,'cb_instructions') else '';n=2
    else:
      s=I.instructions[b] if b in I.instructions else 'db';n=1
      s=str(s)
      if 'd16' in s or 'a16' in s: v=R[o+1]|R[o+2]<<8;n=3;s=s.replace('d16','$%04x'%v).replace('a16','$%04x'%v)
      elif 'r8' in s: v=R[o+1];v=v-256 if v>127 else v;n=2;s=s.replace('pc+r8','$%04x'%(a+2+v)).replace('r8','%d'%v)
      elif 'd8' in s or 'a8' in s: n=2;s=s.replace('d8','$%02x'%R[o+1]).replace('a8','$ff%02x'%R[o+1])
    out.append('%02X:%04X %-8s %s'%(bank if a>=0x4000 else 0,a,R[o:o+n].hex(),s));a+=n
  return out
for x in sys.argv[2:]:
  b,s,e=x.split(':');print('\n'.join(dis(int(b,16),int(s,16),int(e,16))));print('---')
