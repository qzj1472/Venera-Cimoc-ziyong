import test from 'node:test';
import assert from 'node:assert/strict';
import { inspect } from '../tools/inspect.mjs';
import { validate, read } from '../tools/validate.mjs';

test('published index and legacy Cimoc preserve their real contracts', () => {
    assert.equal(validate().cimocKeys, 155);
});

test('metadata follows script fields instead of stale upstream index', () => {
    const metadata = inspect('class Example extends ComicSource { config = {name:"Example", key:"actual", version:"1.2.3"}; name = this.config.name; key = this.config.key; version = this.config.version; url = "https://example.org/original.js"; url = "https://example.org/final.js"; }');
    assert.equal(metadata.key, 'actual');
    assert.equal(metadata.url, 'https://example.org/final.js');
});

test('dynamic or incompatible scripts are rejected rather than relabeled', () => {
    assert.throws(() => inspect('class Example extends ComicSource { name = "X"; key = makeKey(); version="1.0.0"; }'));
    assert.throws(() => inspect('var SOURCE = {};'));
});

test('class insertion offset handles astral characters before closing brace', () => {
    const text = 'class Example extends ComicSource { name="📖"; key="test"; version="1.0.0"; }';
    const metadata = inspect(text);
    assert.equal([...text][metadata.classEnd], '}');
});

test('class insertion offset respects CRLF and normalization boundaries', () => {
    const original = 'class Example extends ComicSource {\r\nname="📖"; key="test"; version="1.0.0";\r\n}\r\n';
    for (const text of [original, original.replaceAll('\r\n', '\n')]) {
        const metadata = inspect(text);
        const characters = [...text];
        characters.splice(metadata.classEnd, 0, '\nurl="https://example.org/source.js";\n');
        assert.equal(inspect(characters.join('')).url, 'https://example.org/source.js');
    }
});

test('adult and unknown ratings never leak into all-age category', () => {
    const rows = read('catalog/venera.json');
    const safe = new Set(read('venera/safe/index.json').map(row => row.key));
    for (const row of rows) {
        if (row.content_rating !== 'safe') assert(!safe.has(row.key));
    }
});

test('confirmed same-site aliases select one source while retaining provenance', () => {
    const rows = read('catalog/venera.json');
    assert.equal(rows.filter(row => row.site_key === 'baozi').length, 1);
    const group = read('catalog/venera-alternatives.json').find(row => row.site_key === 'baozi');
    assert(group.alternatives.length > 1);
});
