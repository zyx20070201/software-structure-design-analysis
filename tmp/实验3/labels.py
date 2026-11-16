from pathlib import Path
p=Path('tmp/实验3/draw.py');s=p.read_text()
s=s.replace("pos=(160,480)","pos=(160,520)")
s=s.replace("s.edge('R46');s.edge('R67'","s.edge('R46',label='步骤反馈');s.edge('R67'")
s=s.replace("via=[(500,415),(500,730),(795,730)]","via=[(570,415),(570,730),(795,730)]")
p.write_text(s)
