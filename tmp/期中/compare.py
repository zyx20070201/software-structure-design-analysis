from pathlib import Path
from PIL import Image
import hashlib,sys
before,after=map(Path,sys.argv[1:])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert len(list(after.glob('page-*.png')))==80
changed=[i for i in range(1,81) if sha(before/f'page-{i}.png')!=sha(after/f'page-{i}.png')]
print('Changed pages',changed)
for i in changed:
 im=Image.open(after/f'page-{i}.png')
 im.thumbnail((760,1080))
 im.save(after/f'changed-{i}.jpg',quality=92)
