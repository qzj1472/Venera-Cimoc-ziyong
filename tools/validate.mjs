import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { inspect } from './inspect.mjs';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

export const root = resolve(fileURLToPath(new URL('..', import.meta.url)));
export const read = path => JSON.parse(readFileSync(resolve(root, path), 'utf8'));

export function validate() {
    const summary = read('catalog/summary.json');
    const index = read('venera/index.json');
    const catalog = read('catalog/venera.json');
    assert.equal(index.length, summary.venera_sources);
    assert.equal(new Set(index.map(entry => entry.key)).size, index.length);
    assert.deepEqual(index, read('index.json'));
    assert.deepEqual(index.map(row => row.key), read('venera/mirror.json').map(row => row.key));
    assert(read('venera/mirror.json').every(row => !row.url.startsWith('https://raw.githubusercontent.com/')));
    for (const entry of index) {
        assert(entry.name && entry.key && entry.fileName.endsWith('.js'));
        assert.match(entry.version, /^\d+\.\d+\.\d+/);
        assert.match(entry.url, /^https:\/\//);
        const row = catalog.find(item => item.key === entry.key);
        assert(row);
        if (!row.distribution.startsWith('upstream-')) {
            const path = 'venera/scripts/' + entry.key + '.js';
            assert(existsSync(resolve(root, path)));
            const metadata = inspect(readFileSync(resolve(root, path), 'utf8'));
            assert.equal(metadata.key, entry.key);
            assert.equal(metadata.version, entry.version);
            assert.equal(metadata.url, entry.url);
            assert.equal(createHash('sha256').update(readFileSync(resolve(root, path))).digest('hex'), row.published_sha256);
        }
    }
    for (const [category, count] of Object.entries(summary.venera_categories)) {
        const rows = read(`venera/${category}/index.json`);
        assert.equal(rows.length, count);
        assert.equal(new Set(rows.map(row => row.key)).size, rows.length);
        assert(rows.every(row => index.some(item => item.key === row.key && item.url === row.url)));
    }
    const baseline = read('upstream/cimoc/cimoc-miuscapp.json');
    const cimoc = read('cimoc/sourceBaseUrl.json');
    assert.deepEqual(Object.keys(cimoc).sort(), Object.keys(baseline).sort());
    assert.deepEqual(cimoc, read('sourceBaseUrl.json'));
    for (const key of Object.keys(baseline)) {
        if (!['backup_update', 'update_backup_my'].includes(key)) assert.deepEqual(cimoc[key], baseline[key]);
    }
    const cimocCatalog = read('catalog/cimoc.json');
    assert.equal(cimocCatalog.length, Object.keys(baseline).length);
    assert(cimocCatalog.every(row => row.categories.includes('all') && row.languages && row.region));
    assert.equal(catalog.filter(row => row.content_rating === 'unknown').length, summary.venera_categories['unknown-rating']);
    assert(catalog.every(row => row.reading_status === 'unverified'));
    assert(!existsSync(resolve(root, 'xcimoc')));
    assert(!read('catalog/all-sources.json').some(row => row.ecosystem === 'XCimoc'));
    const scripts = readdirSync(resolve(root, 'venera/scripts')).filter(path => path.endsWith('.js'));
    for (const candidate of read('data/venera-candidates.json').filter(row => row.local_file)) {
        assert.equal(createHash('sha256').update(readFileSync(resolve(root, candidate.local_file))).digest('hex'), candidate.sha256);
    }
    assert.equal(scripts.length, summary.venera_vendored_apache + summary.venera_native);
    return { indexEntries: index.length, localScripts: scripts.length, cimocKeys: Object.keys(cimoc).length, categories: Object.keys(summary.venera_categories).length };
}

if (process.argv[1]?.endsWith('validate.mjs')) {
    const result = validate();
    writeFileSync(resolve(root, 'docs/validation.json'), JSON.stringify({ ...result, scope: 'format, syntax, key identity, classification and baseline preservation; not Android runtime' }, null, 2) + '\n');
    console.log(JSON.stringify(result));
}
