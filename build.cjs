const fs = require('fs')
const js = require('esbuild').buildSync({
  entryPoints: ['game.js'],
  bundle: true,
  write: false,
  loader: { '.glb': 'base64' },
  minify: true,
  legalComments: 'inline',
}).outputFiles[0].text
fs.writeFileSync(
  'index.html',
  fs
    .readFileSync('shell.html', 'utf8')
    .replace('/*GAME*/', () => js.replace(/<\/script/gi, '<\\/script')) +
    '<!--\n' +
    fs.readFileSync('THREE-LICENSE') +
    '-->',
)
