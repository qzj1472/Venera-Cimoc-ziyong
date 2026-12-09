import { parse } from 'acorn';
import { readFileSync } from 'node:fs';

function staticValue(node, fields) {
    if (!node) return undefined;
    if (node.type === 'Literal') return node.value;
    if (node.type === 'ArrayExpression') return node.elements.map(value => staticValue(value, fields));
    if (node.type === 'ObjectExpression') {
        const result = {};
        for (const property of node.properties) {
            if (property.type !== 'Property' || property.computed) continue;
            result[property.key.name ?? property.key.value] = staticValue(property.value, fields);
        }
        return result;
    }
    if (node.type === 'MemberExpression' && !node.computed) {
        if (node.object.type === 'ThisExpression') return fields[node.property.name];
        return staticValue(node.object, fields)?.[node.property.name];
    }
    if (node.type === 'BinaryExpression' && node.operator === '+') {
        const left = staticValue(node.left, fields);
        const right = staticValue(node.right, fields);
        if (typeof left === 'string' && typeof right === 'string') return left + right;
    }
    return undefined;
}

export function inspect(text) {
    const ast = parse(text, { ecmaVersion: 'latest', sourceType: 'script' });
    const firstLine = text.split(/\r?\n/).find(line => line.trim().startsWith('class '));
    const className = firstLine?.match(/^class\s+([\w$]+)\s+extends\s+ComicSource/)?.[1];
    const source = ast.body.find(node => node.type === 'ClassDeclaration' && node.id.name === className && node.superClass?.name === 'ComicSource');
    if (!source) throw new Error('Venera 首个 class 行不是 ComicSource');
    const fields = {};
    for (const field of source.body.body) {
        if (field.type === 'PropertyDefinition' && !field.computed) fields[field.key.name] = staticValue(field.value, fields);
    }
    for (const key of ['name', 'key', 'version']) {
        if (typeof fields[key] !== 'string' || !fields[key]) throw new Error('无法静态确定 ' + key);
    }
    if (!/^[A-Za-z0-9_]+$/.test(fields.key)) throw new Error('非法 Venera key');
    if (!/^\d+\.\d+\.\d+(?:[-.][\w]+)?$/.test(fields.version)) throw new Error('非法版本号');
    const homes = [fields.baseUrl, fields.baseURL, fields.config?.baseUrl, fields.config?.baseURL, fields.websiteBaseURL].filter(value => typeof value === 'string' && /^https?:\/\//.test(value));
    return { className, classEnd: Array.from(text.slice(0, source.end - 1)).length, ...fields, homes };
}

if (process.argv[1]?.endsWith('inspect.mjs')) {
    const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
    const results = jobs.map(job => {
        try {
            return { ...job, metadata: inspect(readFileSync(job.path, 'utf8')) };
        } catch (error) {
            return { ...job, error: error.message };
        }
    });
    process.stdout.write(JSON.stringify(results));
}
