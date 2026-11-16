const fs = require('fs');
const path = require('path');
const sharp = require('/Users/zhuyexin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
(async()=>{const dir='tmp/实验2/diagrams';for(const file of fs.readdirSync(dir).filter(x=>x.endsWith('.svg'))){await sharp(path.join(dir,file),{density:240}).png().toFile(path.join(dir,file.replace('.svg','.png')));}console.log('Rendered all diagrams');})();
