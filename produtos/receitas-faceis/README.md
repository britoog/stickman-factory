# Jantar Pra Impressionar: 25 receitas fáceis pra quem não sabe cozinhar

Infoproduto (e-book em PDF) ligado à série animada **"Tentei cozinhar pra impressionar no primeiro encontro"** do canal *Pior Ideia da Minha Vida*. O CTA dos vídeos ("Comente RECEITA que eu te mando no direct") entrega o link de checkout deste produto.

- **Preço sugerido:** R$ 27,00 (use preço "de/por" só se ele tiver existido de verdade)
- **Formato:** PDF A4, 43 páginas
- **Garantia:** 7 dias (padrão Kiwify/Hotmart, CDC art. 49)

## Arquivos

| Arquivo | O que é |
|---|---|
| `ebook.pdf` | **O produto final**: o arquivo que o comprador recebe |
| `capa_produto.png` | Capa quadrada 1080×1080 (imagem do produto na plataforma e post) |
| `mockup_3d.png` | Mockup 3D 1080×1350 (página de vendas, checkout, stories, feed) |
| `pagina_de_vendas.md` | Copy completa da página de vendas |
| `kiwify_cadastro.md` | O que preencher na Kiwify (e notas para Hotmart) + como pegar o link de checkout |
| `mensagens_dm.md` | Textos da automação de direct da palavra "RECEITA", respostas de comentário e versão "link na bio" |
| `receitas.py` | Conteúdo das 25 receitas (edite aqui para mudar uma receita) |
| `build.py` | Monta o `ebook.html` (capa, sumário com páginas, receitas, bônus) |
| `ebook.html` + `style.css` | E-book em HTML/CSS (gerado; o CSS é editável) |
| `capa_produto.html`, `mockup_3d.html` | Fontes HTML das imagens |
| `render.js` | Gera o PDF e as imagens com Playwright + Chromium e avisa se alguma página estourou |

## Como regenerar o PDF e as imagens

Requisitos: Python 3, Node.js com o pacote `playwright` disponível e o Chromium do Playwright; fontes **Inter** e **Noto Color Emoji** instaladas no sistema.

```bash
cd produtos/receitas-faceis
python3 build.py && node render.js
```

Saída esperada: `Layout OK: nenhuma página estourada.` e os arquivos `ebook.pdf`, `capa_produto.png` e `mockup_3d.png` atualizados. Se aparecer `AVISOS DE LAYOUT`, encurte o texto da página indicada (em `receitas.py` ou `build.py`) e rode de novo. O sumário recalcula os números de página sozinho.

## Checklist de lançamento

- [ ] Ler o `ebook.pdf` inteiro uma vez (de preferência no celular)
- [ ] Criar o produto na Kiwify (ou Hotmart) seguindo `kiwify_cadastro.md`
- [ ] Subir o `ebook.pdf` (área de membros ou arquivo) e a `capa_produto.png`
- [ ] Configurar preço (R$ 27), garantia de 7 dias e e-mail de suporte
- [ ] Montar a página de vendas com `pagina_de_vendas.md` + `mockup_3d.png`
- [ ] Aguardar a aprovação do produto (se a plataforma exigir)
- [ ] Copiar o link de checkout e fazer uma compra de teste (depois pedir reembolso)
- [ ] Trocar `{{LINK}}` em `mensagens_dm.md` e configurar a automação do gatilho "RECEITA" (Instagram)
- [ ] Colocar o link na bio do TikTok/Instagram
- [ ] Testar a automação com uma conta secundária (comentar "RECEITA" e ver a DM chegar)
- [ ] Publicar as partes 1, 2 e 3 da série com o CTA
- [ ] Responder manualmente as DMs que fugirem do roteiro nas primeiras 24 h
- [ ] Quando houver compradores satisfeitos, pedir depoimentos reais (com autorização) e adicionar na página
