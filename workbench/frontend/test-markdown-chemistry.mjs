import assert from 'node:assert/strict';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createServer} from 'vite';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {default:Markdown,prepareMarkdown}=await vite.ssrLoadModule('/src/Markdown.tsx');
 // Preserve delimiters and chemical formulas in both display and inline math.
 const block=String.raw`\[
\ce{CH2-C(OOH)(CH3)-CH2 ->[\Delta] CH2-C(O^\bullet)(CH3)-CH2 + ^\bullet OH}
\]`;
 const inline=String.raw`\(\ce{CH3-C(=O)-CH2-}\)`;
 const render=text=>renderToStaticMarkup(React.createElement(Markdown,{text}));
 const display=render(block), sentence=render('产物包含 '+inline+' 片段。');
 assert.match(display,/class="katex-display"/);
 assert.match(display,/class="katex"/);
 assert.match(display,/<annotation encoding="application\/x-tex">\\ce\{/);
 assert.doesNotMatch(display,/katex-error|\\\[/);
 assert.match(sentence,/class="katex"/);
 assert.doesNotMatch(sentence,/katex-error|katex-display|\\\(/);
 const code=['````tex',block,block,'````','~~~tex',inline,'~~~','``'+inline+'``'].join('\n');
 assert.equal(prepareMarkdown(code),code);
 assert.doesNotMatch(render(code),/class="katex/);
 const dollar=render(String.raw`$\ce{H2O}$ and $$x^2$$`);
 assert.equal((dollar.match(/class="katex"/g)||[]).length,2);
 assert.doesNotMatch(dollar,/katex-error/);
 const branch='[C@H](F)[CH2][P](=[O])([O])[O]';
 for(const mechanism of [true,false]){
  const fragment=renderToStaticMarkup(React.createElement(Markdown,{text:'**'+branch+'** [ref](https://example.org)',mechanism}));
  assert.ok(fragment.includes(branch),fragment);
  assert.equal((fragment.match(/<a /g)||[]).length,1);
  assert.ok(fragment.includes('https://example.org'));
 }
 assert.equal(prepareMarkdown('`[C:1](=O)[O:2]`'),'`[C:1](=O)[O:2]`');
 const longFragment='[C@H](F)CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC';
 assert.ok(render(longFragment).includes(longFragment));
 const mixed=String.raw`**Step 1.** Breaks to $$\ce{...-CH2^{\bullet} + ^{\bullet}CH(Ph)}$$ and SMILES \`C=Cc1ccccc1\`.`;
 const shown=renderToStaticMarkup(React.createElement(Markdown,{text:mixed}));
 assert.match(shown,/class="katex/);
 assert.doesNotMatch(shown,/katex-error/);
 const reaction=String.raw`\[\mathrm{A{-}B}\xrightarrow{\Delta}\mathrm{A}^{\bullet}+{}^{\bullet}\mathrm{B}\]`;
 const markup=render(reaction);
 assert.match(markup,/xrightarrow/);
 assert.equal((markup.match(/\\bullet/g)||[]).length,2);
 assert.doesNotMatch(markup,/katex-error/);
 const unsupported=render(String.raw`\[A\unknownArrow{X}B^\bullet\]`);
 assert.match(unsupported,/unknownArrow/);
 assert.match(unsupported,/bullet/);
 console.log('PASS chemical math, existing dollars and verbatim code.');
}finally{await vite.close()}
