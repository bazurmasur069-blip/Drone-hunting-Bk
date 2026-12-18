// Собирает web-часть для Capacitor: корневой index.html -> www/index.html.
// Локальные ассеты (www/vendor) остаются на месте.
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
mkdirSync(join(root, 'www'), { recursive: true });
copyFileSync(join(root, 'index.html'), join(root, 'www', 'index.html'));
console.log('www/index.html is up to date');
