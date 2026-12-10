// Offline test-only DOM adapter. No browser, network, or external packages.
const fs = require('node:fs');
const vm = require('node:vm');
const input = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));

function splitOutside(s, delimiter) {
  let quote = null, depth = 0, buffer = '', parts = [];
  for (const c of s) {
    if (quote) { buffer += c; if (c === quote) quote = null; continue; }
    if (c === '"' || c === "'") { quote = c; buffer += c; continue; }
    if (c === '[' || c === '(') depth++;
    if (c === ']' || c === ')') depth--;
    if (!depth && c === delimiter) { if (buffer.trim()) parts.push(buffer.trim()); buffer = ''; }
    else buffer += c;
  }
  if (buffer.trim()) parts.push(buffer.trim());
  return parts;
}
function simple(el, selector) {
  let s = selector;
  if (s[0] === '*') s = s.slice(1);
  const tag = s.match(/^[A-Za-z][\w-]*/);
  if (tag) { if (el.tagName.toLowerCase() !== tag[0].toLowerCase()) return false; s = s.slice(tag[0].length); }
  while (s.length) {
    const cls = s.match(/^\.([\w-]+)/);
    if (cls) { if (!(el.attrs.class || '').split(/\s+/).includes(cls[1])) return false; s = s.slice(cls[0].length); continue; }
    const attr = s.match(/^\[([\w-]+)(?:(\^=|\*=|=)['"]([^'"]*)['"])?\]/);
    if (attr) {
      const value = el.getAttribute(attr[1]);
      if (value === null || (attr[2] === '=' && value !== attr[3]) ||
          (attr[2] === '^=' && !value.startsWith(attr[3])) || (attr[2] === '*=' && !value.includes(attr[3]))) return false;
      s = s.slice(attr[0].length); continue;
    }
    const not = s.match(/^:not\(([^()]*)\)/);
    if (not) { if (simple(el, not[1])) return false; s = s.slice(not[0].length); continue; }
    throw Error('Unsupported offline selector: ' + selector);
  }
  return true;
}
function matches(el, selector) {
  if (!el || el.nodeType !== 1) return false;
  return splitOutside(selector, ',').some(group => {
    const parts = splitOutside(group, ' ');
    if (!simple(el, parts.pop())) return false;
    let parent = el.parentElement;
    while (parts.length) {
      const part = parts.pop();
      while (parent && !simple(parent, part)) parent = parent.parentElement;
      if (!parent) return false;
      parent = parent.parentElement;
    }
    return true;
  });
}
function styleValue(el, key) {
  const entries = (el.attrs.style || '').split(';').map(x => x.split(':').map(s => s.trim()));
  return entries.find(x => x[0] === key)?.[1] || '';
}
function hiddenGeometry(el) {
  for (let e = el; e; e = e.parentElement) if (styleValue(e, 'display') === 'none' || e.hasAttribute('hidden')) return true;
  return false;
}
function computedStyle(el) {
  let visibility = '';
  for (let e = el; e && !visibility; e = e.parentElement) visibility = styleValue(e, 'visibility');
  return {display: el.hasAttribute('hidden') ? 'none' : styleValue(el, 'display') || 'block', visibility: visibility || 'visible'};
}
function inflate(obj, parent = null) {
  if (typeof obj === 'string') return {nodeType:3, textContent:obj, nodeValue:obj, parentElement:parent, parentNode:parent};
  const el = {
    nodeType:1, tagName:obj.tag.toUpperCase(), attrs:obj.attrs, parentElement:parent, parentNode:parent, childNodes:[],
    getAttribute(name) { return Object.hasOwn(this.attrs, name) ? this.attrs[name] : null; },
    hasAttribute(name) { return Object.hasOwn(this.attrs, name); },
    matches(selector) { return matches(this, selector); },
    closest(selector) { for (let n = this; n; n = n.parentElement) if (matches(n, selector)) return n; return null; },
    contains(other) { for (let n = other; n; n = n.parentElement) if (n === this) return true; return false; },
    getBoundingClientRect() { return hiddenGeometry(this) ? {width:0,height:0} : {width:100,height:100}; },
    getClientRects() { return hiddenGeometry(this) ? [] : [this.getBoundingClientRect()]; },
    querySelectorAll(selector) {
      const out = [];
      const visit = node => { for (const child of node.children) { if (matches(child, selector)) out.push(child); visit(child); } };
      visit(this); return out;
    },
    querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  };
  el.childNodes = obj.children.map(child => inflate(child, el));
  Object.defineProperty(el, 'children', {get() { return this.childNodes.filter(c => c.nodeType === 1); }});
  Object.defineProperty(el, 'textContent', {get() { return this.childNodes.map(c => c.textContent).join(''); }});
  Object.defineProperty(el, 'innerText', {get() { return this.textContent; }});
  return el;
}
const syntax = input.javascript.map(script => {
  try { new vm.Script('(' + script.code + '\n)'); return {name:script.name,status:'passed'}; }
  catch (error) { return {name:script.name,status:'failed',error:String(error)}; }
});
const cases = input.cases.map(test => {
  const context = {document:inflate(test.tree),location:{href:input.startUrl},URL,getComputedStyle:computedStyle,
    Node:{ELEMENT_NODE:1,TEXT_NODE:3},selectors:input.selectors};
  try {
    const actual = new vm.Script('(' + input.grid + '\n)(selectors)').runInNewContext(context, {timeout:2000});
    const assertions = [{name:'row count',expected:test.expected.length,actual:actual.items.length,passed:actual.items.length === test.expected.length}];
    test.expected.forEach((expected, i) => {
      for (const [key,value] of Object.entries(expected)) assertions.push({name:`row ${i} ${key}`,expected:value,
        actual:actual.items[i]?.[key] ?? null,passed:(actual.items[i]?.[key] ?? null) === value});
    });
    return {name:test.name,provenance:test.provenance,actual,assertions,status:assertions.every(x => x.passed) ? 'passed' : 'failed'};
  } catch (error) { return {name:test.name,provenance:test.provenance,status:'failed',error:String(error)}; }
});
process.stdout.write(JSON.stringify({javascriptSyntax:syntax,cases}, null, 2));
