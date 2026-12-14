# Cadastro do produto: Kiwify (e notas para Hotmart)

> As plataformas mudam nomes de menus com frequência. Se algum campo abaixo estiver com outro nome, procure o equivalente mais próximo.

## Arquivos que você vai usar

| Para quê | Arquivo |
|---|---|
| Arquivo entregue ao comprador | `ebook.pdf` |
| Imagem/capa do produto (quadrada) | `capa_produto.png` (1080×1080) |
| Imagem da página de vendas / checkout | `mockup_3d.png` (1080×1350) |
| Texto da página de vendas | `pagina_de_vendas.md` |

---

## Kiwify: campos para preencher

**Nome do produto**
```
Jantar Pra Impressionar: 25 receitas fáceis pra quem não sabe cozinhar
```

**Descrição curta** (até 200 caracteres; este texto tem 167)
```
E-book com 25 receitas fáceis e passo a passo pra quem nunca cozinhou, incluindo o macarrão de limão do vídeo. Bônus: cardápios, lista de compras e dicas de segurança.
```

**Descrição longa**
```
Eu coloquei fogo na cozinha tentando fazer risoto de camarão no primeiro encontro. A noite foi salva por um macarrão cremoso de limão de 15 minutos, ensinado pela mãe da minha date, que é chef profissional.

Este e-book reúne 25 receitas fáceis pra quem não sabe cozinhar e quer acertar na hora de receber alguém:
• A receita do vídeo: macarrão cremoso de limão em 15 minutos
• 5 entradas rápidas, 14 pratos principais (massas, frango, peixe e vegetarianos) e 5 sobremesas fáceis
• Em cada receita: tempo, rendimento, dificuldade, ingredientes com medidas, passo a passo, a dica "não erre nisso" e a dica "pra impressionar" (montagem de restaurante)

Bônus no mesmo arquivo:
• 3 cardápios prontos com cronograma (primeiro encontro, almoço de família, jantar com amigos)
• Lista de compras pra imprimir
• Kit básico de cozinha (o mínimo)
• 10 erros que quase queimaram minha cozinha (dicas de segurança)

Formato: PDF com 43 páginas, para ler no celular, tablet ou computador, ou imprimir.
Garantia de 7 dias.
```

**Categoria:** Gastronomia / Culinária (se não houver, use "Estilo de vida" ou a mais próxima).

**Tipo de produto:** Produto digital → e-book/arquivo.

**Preço sugerido:** R$ 27,00 (preço de entrada pensado para compra por impulso vinda do vídeo).
- Parcelamento: deixe o padrão da plataforma.
- Preço "de/por" (ex.: R$ 47 riscado): **use só se o produto tiver sido vendido por esse valor de verdade.** Caso contrário, mostre apenas R$ 27.

**Método de entrega (escolha um):**
1. **Área de membros da Kiwify** (recomendado): crie um curso/área com um módulo "E-book" e uma aula "Baixar o e-book" com o `ebook.pdf` como material anexo. O comprador recebe o login por e-mail.
2. **Arquivo/link de download**: se a sua conta oferecer entrega direta de arquivo, faça upload do `ebook.pdf`.

**Imagem do produto:** `capa_produto.png`

**Garantia / política de reembolso:** 7 dias.
Texto de apoio (se houver campo):
```
Garantia incondicional de 7 dias, conforme o art. 49 do Código de Defesa do Consumidor. Peça o reembolso pela própria plataforma dentro do prazo e receba 100% do valor.
```

**E-mail de suporte:** [seu e-mail de atendimento]
**Página de vendas:** se for usar a página da Kiwify, cole os blocos de `pagina_de_vendas.md`; se tiver página própria, informe a URL.

---

## Passo a passo: do cadastro ao link que vai no direct

1. Entre na Kiwify → **Produtos** → **Criar produto**.
2. Preencha nome, descrições, categoria e imagem (campos acima). Salve.
3. Configure a **entrega** (área de membros com o PDF anexado, ou upload do arquivo).
4. Em **Preços/Ofertas**, crie a oferta de R$ 27,00 e confira as formas de pagamento (Pix, cartão, boleto).
5. Configure a **garantia de 7 dias** e o e-mail de suporte.
6. Personalize o **checkout**: use o `mockup_3d.png` como banner e um título curto, como "Jantar Pra Impressionar: acesso imediato".
7. Aguarde a **aprovação do produto** pela plataforma, se ela for exigida para a sua conta.
8. Copie o **link de checkout** da oferta (na tela da oferta/produto, opção "copiar link").
9. **Teste o link** numa aba anônima: confira preço, nome e imagem. Se possível, faça uma compra de teste (e peça o reembolso) para ver o e-mail de acesso chegando e o PDF abrindo.
10. Cole o link no lugar de `{{LINK}}` em `mensagens_dm.md` e na ferramenta de automação de direct (veja aquele arquivo).
11. Para medir as vendas por vídeo, crie links com **UTM** (ex.: `?utm_source=instagram&utm_campaign=serie_encontro_p3`) ou um link por rede social, se a plataforma permitir.

---

## Notas para a Hotmart

- **Cadastro:** Produtos → Cadastrar produto → formato **E-book** (ou "Área de membros" se for entregar pela Hotmart Club).
- **Nome, descrições e imagem:** os mesmos de cima. A imagem quadrada vai no campo de imagem do produto.
- **Categoria:** Gastronomia (ou a mais próxima disponível).
- **Garantia:** selecione 7 dias.
- **Entrega:** faça upload do `ebook.pdf` como arquivo do produto ou crie a área de membros (Hotmart Club) com o PDF.
- **Aprovação:** a Hotmart revisa os produtos antes de liberar a venda. Evite promessas de resultado na descrição (os textos acima já estão nesse padrão).
- **Link:** depois de aprovado, copie o **link de pagamento** da oferta (seção de links/ofertas) e use no lugar de `{{LINK}}`.
- **Preço:** R$ 27,00. A Hotmart pode exibir parcelamento automaticamente.

## Antes de publicar (checagem rápida)

- [ ] PDF abre no celular e no computador
- [ ] Preço e nome corretos no checkout
- [ ] Garantia de 7 dias ativa
- [ ] E-mail de suporte respondendo
- [ ] Nenhum depoimento inventado e nenhum preço "de" que não existiu
- [ ] Compra de teste feita e acesso recebido
