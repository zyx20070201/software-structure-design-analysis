from pathlib import Path
p=Path('tmp/实验3/model.py');s=p.read_text().replace('与D31针对学习者','与D30针对学习者');p.write_text(s)
p=Path('tmp/实验3/build.py');s=p.read_text()
for a,b in [('支撑D20/D21版本语义','支撑D19/D20版本语义'),('合为D32','合为D31'),('D36为目标','D35为目标'),('D37为单版','D36为单版'),('D38为嵌入步骤','D37为嵌入步骤'),('D41和V07承接','D40和V07承接')]:s=s.replace(a,b)
p.write_text(s)
