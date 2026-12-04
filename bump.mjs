// Usage : node bump.mjs   — à lancer après toute modification de index.html.
// Met à jour la version affichée dans l'appli, le nom du cache du service worker et version.json,
// pour que la pastille « À jour » et la mise à jour hors ligne fonctionnent sur l'iPhone.
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
let html = readFileSync('index.html', 'utf8');
const neutral = html.replace(/const APP_VERSION='[^']*', APP_DATE='[^']*';/, "const APP_VERSION='', APP_DATE='';");
const v = createHash('md5').update(neutral).digest('hex').slice(0, 8);
const d = new Date().toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'Pacific/Tahiti' });
html = html.replace(/const APP_VERSION='[^']*', APP_DATE='[^']*';/, `const APP_VERSION='${v}', APP_DATE='${d}';`);
writeFileSync('index.html', html);
writeFileSync('version.json', JSON.stringify({ v, d }));
writeFileSync('sw.js', readFileSync('sw.js', 'utf8').replace(/const C='[^']*'/, `const C='anglais-${v}'`));
console.log('version', v, d);
