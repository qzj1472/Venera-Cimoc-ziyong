import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import vm from 'node:vm';
import { parseHTML } from 'linkedom';
import { inspect } from './inspect.mjs';

function request(job) {
    return new Promise((resolve, reject) => {
        const child = spawn(process.env.PYTHON || 'python', ['tools/http_probe.py'], { stdio: ['pipe', 'pipe', 'pipe'], timeout: 40000 });
        let output = '';
        let errors = '';
        child.stdout.on('data', data => { output += data; });
        child.stderr.on('data', data => { errors += data; });
        child.on('error', reject);
        child.on('close', code => {
            if (code !== 0) reject(new Error(errors.slice(-1500)));
            else {
                try { resolve(JSON.parse(output)); } catch (error) { reject(error); }
            }
        });
        child.stdin.end(JSON.stringify(job));
    });
}

class HtmlDocument {
    constructor(text) { this.document = parseHTML(text).document; }
    querySelectorAll(selector) {
        return [...this.document.querySelectorAll(selector)].map(node => ({ attributes: Object.fromEntries([...node.attributes].map(attribute => [attribute.name, attribute.value])), text: node.textContent }));
    }
    dispose() { this.document = null; }
}

const cases = [
    { key: 'xkcd', keyword: '3314' },
    { key: 'terrahistoricus', keyword: '' },
    { key: 'naver_webtoon_ko', keyword: '817945' },
];
const results = [];
for (const test of cases) {
    const evidence = { key: test.key, checkedAt: new Date().toISOString(), steps: [], requests: [] };
    try {
        const text = readFileSync(`venera/scripts/${test.key}.js`, 'utf8');
        const metadata = inspect(text);
        const context = vm.createContext({
            ComicSource: class {}, Comic: class { constructor(value) { Object.assign(this, value); } },
            ComicDetails: class { constructor(value) { Object.assign(this, value); } }, HtmlDocument,
            Network: { get: async (url, headers) => {
                const response = await request({ url, headers });
                const { body, ...log } = response;
                evidence.requests.push(log);
                return response;
            } },
        });
        const source = vm.runInContext(text + `\nnew ${metadata.className}()`, context, { timeout: 1000 });
        const found = await source.search.load(test.keyword, [], 1);
        assert(found.comics.length > 0);
        const comic = found.comics[0];
        evidence.steps.push({ operation: 'search', count: found.comics.length, sampleId: comic.id, sampleTitle: comic.title });
        const info = await source.comic.loadInfo(comic.id);
        const chapters = Object.keys(info.chapters);
        assert(chapters.length > 0);
        evidence.steps.push({ operation: 'details-and-chapters', count: chapters.length, first: chapters[0], last: chapters.at(-1) });
        if (test.key === 'naver_webtoon_ko') assert(chapters.every((key, index) => index === 0 || Number(key.slice(3)) > Number(chapters[index - 1].slice(3))));
        const chapter = chapters.at(-1);
        const pages = await source.comic.loadEp(comic.id, chapter);
        assert(pages.images.length > 0);
        evidence.steps.push({ operation: 'chapter-images', count: pages.images.length, chapter });
        const config = source.comic.onImageLoad ? await source.comic.onImageLoad(pages.images[0], comic.id, chapter) : { url: pages.images[0] };
        const image = await request({ url: config.url, headers: config.headers, image: true });
        assert.equal(image.status, 200);
        assert.match(image.contentType, /^image\//);
        assert(image.imageSignature && image.bytes > 100);
        evidence.steps.push({ operation: 'image-bytes', ...image });
        evidence.status = 'passed';
    } catch (error) {
        evidence.status = 'failed';
        evidence.error = error.message;
    }
    results.push(evidence);
    console.log(test.key + ': ' + evidence.status);
}
writeFileSync('docs/runtime-smoke.json', JSON.stringify({ environment: 'Node compatibility adapter with Python HTTPS requests using local system routing; not Android APK', scope: 'search, details, chapters, image listing and one image body per source', results }, null, 2) + '\n');
if (results.some(result => result.status !== 'passed')) process.exitCode = 1;
