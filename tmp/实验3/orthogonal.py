from pathlib import Path
p=Path('tmp/实验3/draw.py');s=p.read_text();old="r=R[rid];a=self.port(r['a'],pa);b=self.port(r['b'],pb);pts=[a]+(via or [])+[b]"
new="r=R[rid];a=self.port(r['a'],pa);b=self.port(r['b'],pb)\n  if via is None and pa[0]=='B' and pb[0]=='T' and a[0]!=b[0]:via=[(a[0],(a[1]+b[1])/2),(b[0],(a[1]+b[1])/2)]\n  pts=[a]+(via or [])+[b]"
assert old in s;s=s.replace(old,new);p.write_text(s)
