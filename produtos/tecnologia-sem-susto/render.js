// Gera ebook.pdf, capa_produto.png e mockup_3d.png com Playwright + Chromium.
// Uso: python3 build.py && node render.js
const path = require('path');
const { chromium } = require('playwright');
const dir = __dirname;
const url = f => 'file://' + path.join(dir, f);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(url('ebook.html'), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);

  // Verificação de layout: conteúdo estourando a página ou invadindo as caixas de dicas.
  const problemas = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('.page').forEach((pg, i) => {
      const r = pg.getBoundingClientRect();
      const limite = r.bottom - 20 * 3.78; // acima do rodapé
      const dicas = pg.querySelector('.dicas');
      const teto = dicas ? dicas.getBoundingClientRect().top - 3 * 3.78 : limite;
      pg.querySelectorAll('.corpo, .cartao, .cartao-claro, .erros, .legenda, ol, ul, table, .nota, .alerta, .legal, .lista-div, .geladeira, .texto').forEach(el => {
        if (el.closest('.dicas')) return;
        const b = el.getBoundingClientRect().bottom;
        const max = (el.classList.contains('legal')) ? limite + 3 : (dicas ? teto : limite);
        if (b > max + 0.5) out.push(`página ${i + 1}: .${el.className || el.tagName} passa ${(b - max) / 3.78 | 0} mm`);
      });
      if (dicas && dicas.getBoundingClientRect().bottom > limite + 1) out.push(`página ${i + 1}: dicas sobre o rodapé`);
    });
    return out;
  });
  if (problemas.length) console.log('AVISOS DE LAYOUT:\n' + problemas.join('\n'));
  else console.log('Layout OK: nenhuma página estourada.');

  await page.pdf({ path: path.join(dir, 'ebook.pdf'), preferCSSPageSize: true, printBackground: true });
  console.log('ebook.pdf gerado');

  for (const [html, png, w, h] of [['capa_produto.html', 'capa_produto.png', 1080, 1080],
                                   ['mockup_3d.html', 'mockup_3d.png', 1080, 1350]]) {
    const p = await browser.newPage({ viewport: { width: w, height: h } });
    await p.goto(url(html), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(dir, png) });
    await p.close();
    console.log(png + ' gerado');
  }
  await browser.close();
})();
