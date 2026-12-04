// Usage : node bump.mjs   — à lancer après toute modification de index.html.
// Met à jour la version affichée dans l'appli, le nom du cache du service worker et version.json,
// pour que la pastille « À jour » et la mise à jour hors ligne fonctionnent sur l'iPhone.
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
let html = readFileSync('index.html', 'utf8');
const neutral = html.replace(/const APP_VERSION='[^']*', APP_DATE='[^']*';/, "const APP_VERSION='', APP_DATE='';");
const audioList = existsSync('audio') ? readdirSync('audio').filter(f => f.endsWith('.mp3')).sort().join(',') : '';
const v = createHash('md5').update(neutral + audioList).digest('hex').slice(0, 8);
const d = new Date().toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'Pacific/Tahiti' });
html = html.replace(/const APP_VERSION='[^']*', APP_DATE='[^']*';/, `const APP_VERSION='${v}', APP_DATE='${d}';`);
writeFileSync('index.html', html);
writeFileSync('version.json', JSON.stringify({ v, d }));
// Les mp3 des phrases à répéter (audio/) sont ajoutés au cache hors ligne, et leur liste entre dans la version.
const audio = existsSync('audio') ? readdirSync('audio').filter(f => f.endsWith('.mp3')).sort().map(f => 'audio/' + f) : [];
let sw = readFileSync('sw.js', 'utf8');
const base = JSON.parse(sw.match(/FILES=(\[[^\]]*\])/)[1]).filter(f => !f.startsWith('audio/'));
sw = sw.replace(/FILES=\[[^\]]*\]/, 'FILES=' + JSON.stringify(base.concat(audio)));
writeFileSync('sw.js', sw.replace(/const C='[^']*'/, `const C='anglais-${v}'`));
console.log('version', v, d);
