"""初期版・後期版のどちらに当てても同じROMになる IPS を作り、両方に当てて確かめる
（どちらか一方とでも違うバイトを全部パッチに入れる）"""
import sys,zlib
if len(sys.argv)!=5: sys.exit('使い方: mkpatch.py 初期版 後期版 完成ROM 出力.ips')
a,b,t=(open(p,'rb').read() for p in sys.argv[1:4])
N=len(a);need=[i>=N or a[i]!=t[i] or b[i]!=t[i] for i in range(len(t))]
out=bytearray(b'PATCH');i=0;L=len(t)
runs=[]
while i<L:
  if not need[i]:i+=1;continue
  s=i;e=i+1;gap=0;j=e
  while j<L and j-e<6:
    if need[j]:e=j+1
    j+=1
  runs.append((s,e));i=e
for s,e in runs:
  p=s
  while p<e:
    if p==0x454f46:p-=1
    # RLE
    q=p
    while q<e and t[q]==t[p] and q-p<65535:q+=1
    if q-p>=9:
      out+=p.to_bytes(3,'big')+b'\0\0'+(q-p).to_bytes(2,'big')+t[p:p+1];p=q;continue
    q=p
    while q<e and q-p<65535:
      if q+9<=e and len(set(t[q:q+9]))==1:break
      q+=1
    q=max(q,p+1);out+=p.to_bytes(3,'big')+(q-p).to_bytes(2,'big')+t[p:q];p=q
out+=b'EOF';open(sys.argv[4],'wb').write(out)
def ap(rom,ips):
  r=bytearray(rom);p=5
  while ips[p:p+3]!=b'EOF' or p+3!=len(ips):
    o=int.from_bytes(ips[p:p+3],'big');n=int.from_bytes(ips[p+3:p+5],'big');p+=5
    if n:d=ips[p:p+n];p+=n
    else:n=int.from_bytes(ips[p:p+2],'big');d=ips[p+2:p+3]*n;p+=3
    if len(r)<o+n:r+=bytes(o+n-len(r))
    r[o:o+n]=d
  return bytes(r)
for n,x in(('初期版',a),('後期版',b)):
  z=ap(x,bytes(out));ok=z==t;print(n,'CRC32 %08X'%zlib.crc32(x),'->','%08X'%zlib.crc32(z),'一致' if ok else '不一致')
  if not ok:sys.exit(1)
print('patch',len(out),'CRC32 %08X'%zlib.crc32(out))
