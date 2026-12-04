import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import MarkdownIt from 'markdown-it';
import GithubSlugger from 'github-slugger';
const here = path.dirname(fileURLToPath(import.meta.url));
process.chdir(path.resolve(here, '../..'));
const md = new MarkdownIt({html: true});
const base = process.env.M1_DOCS_BASE ?? '4b89e0840cc814f2bf482467bf075bf16ecadbd6';
const list = (args) => execFileSync('git', args, {encoding: 'utf8'}).split('\0');
const files = [...new Set([
  ...list(['diff', '--name-only', '--diff-filter=ACMR', '-z', base]),
  ...list(['ls-files', '-oz', '--exclude-standard']),
])].filter(file => file.endsWith('.md') && fs.existsSync(file)).sort();
if (!files.length) throw new Error('No Markdown files in validation scope.');
const cache = new Map();
function parse(file) {
  if (!cache.has(file)) {
    const content = fs.readFileSync(file, 'utf8');
    const tokens = md.parse(content, {});
    const slugger = new GithubSlugger();
    const anchors = new Set();
    const links = [];
    const diagrams = [];
    tokens.forEach((token, index) => {
      if (token.type === 'heading_open') {
        const inline = tokens[index + 1];
        const heading = inline.children.map(child =>
          ['text', 'code_inline', 'image'].includes(child.type) ? child.content : '').join('');
        anchors.add(slugger.slug(heading));
      }
      if (token.type === 'fence' && token.info.trim() === 'mermaid')
        diagrams.push({line: token.map[0] + 1, source: token.content});
      for (const child of token.children ?? []) {
        if (child.type === 'link_open') links.push([child.attrGet('href'), token.map?.[0] + 1]);
        if (child.type === 'image') links.push([child.attrGet('src'), token.map?.[0] + 1]);
      }
    });
    for (const match of content.matchAll(/<a\s+(?:name|id)=["']([^"']+)["']/gi))
      anchors.add(match[1]);
    cache.set(file, {anchors, links, diagrams});
  }
  return cache.get(file);
}
let checkedLinks = 0;
let checkedAnchors = 0;
const diagrams = [];
const broken = [];
for (const file of files) {
  const rendered = parse(path.resolve(file));
  for (const [href, line] of rendered.links) {
    if (/^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(href)) continue;
    const [target, anchor] = href.split('#');
    const resolved = path.resolve(path.dirname(file), decodeURIComponent(target || path.basename(file)));
    checkedLinks++;
    if (!fs.existsSync(resolved)) {
      broken.push(`${file}:${line}: missing ${href}`);
    } else if (anchor) {
      checkedAnchors++;
      if (!resolved.endsWith('.md') || !parse(resolved).anchors.has(decodeURIComponent(anchor)))
        broken.push(`${file}:${line}: invalid anchor ${href}`);
    }
  }
  diagrams.push(...rendered.diagrams.map(diagram => ({file, ...diagram})));
}
if (process.argv.includes('--render') && !broken.length) {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'm1-diagrams-'));
  try {
    for (const [index, diagram] of diagrams.entries()) {
      const source = path.join(temp, `block-${index}.mmd`);
      fs.writeFileSync(source, diagram.source);
      execFileSync(path.join(here, 'node_modules/.bin/mmdc'),
        ['-i', source, '-o', path.join(temp, `block-${index}.svg`)],
        {stdio: 'pipe'});
      console.log(`Rendered ${diagram.file}:${diagram.line}`);
    }
  } finally {
    fs.rmSync(temp, {recursive: true, force: true});
  }
}
console.log(`${files.length} Markdown files parsed, ${checkedLinks} relative links and ${checkedAnchors} anchors checked, ${diagrams.length} Mermaid blocks extracted.`);
for (const issue of broken) console.error(issue);
process.exitCode = broken.length ? 1 : 0;
