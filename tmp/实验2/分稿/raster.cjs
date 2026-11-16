const fs = require('node:fs/promises');
const path = require('node:path');
const sharp = require('sharp');
const diagrams = path.join(__dirname, 'diagrams');
(async () => {
  const entries = await fs.readdir(diagrams);
  await Promise.all(entries.filter(file => file.endsWith('.svg')).map(file =>
    sharp(path.join(diagrams, file), {density: 160}).png()
      .toFile(path.join(diagrams, file.replace(/\.svg$/, '.png')))
  ));
})().catch(error => { console.error(error); process.exitCode = 1; });
