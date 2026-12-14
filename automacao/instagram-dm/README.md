# Automação "Comente PALAVRA → link no direct" (Instagram)

Exemplo: alguém comenta **RECEITA** no Reel. Em segundos recebe no direct a mensagem com o link clicável do produto, e o comentário dela ganha a resposta pública "Te mandei no direct! 📩".

**Caminho escolhido: A (ManyChat).** O B fica de reserva, para quando o plano grátis do ManyChat não der mais conta.

## A) ManyChat (parceiro oficial da Meta) ✅ caminho escolhido
1. Crie uma conta em manychat.com e conecte o Instagram (a conta precisa ser **Profissional**).
2. Automation → **"Comment → DM"** (ou o template *Auto-DM links from comments*).
   - Gatilho: comentário contendo `RECEITA` em **qualquer post** (ou nos 3 Reels da série).
   - Mensagem: copie de `produtos/receitas-faceis/mensagens_dm.md` e cole o link do Kiwify.
   - Ative a resposta pública ao comentário (com variações).
3. Teste comentando de outra conta.
4. Publique o Reel com a chamada no fim do vídeo (já está nos vídeos) **e na primeira linha da legenda** ("Comenta RECEITA que eu te mando no direct 👇"). Fixe esse comentário.
5. Bônus: cada comentário com a palavra-chave também ajuda o alcance do Reel.

Limites do plano grátis: só **25 contatos ativos por mês** e marca d'água. Serve para validar. Com tração, o Essential custa a partir de ~US$ 14/mês.

## B) Reserva: este worker (Cloudflare) + API oficial do Instagram
Custo zero (o plano grátis do Cloudflare aguenta 100 mil chamadas por dia), mas tem burocracia com a Meta.

1. **App na Meta** (developers.facebook.com) → tipo *Business* → produto **Instagram** (API com login do Instagram).
2. Permissões: `instagram_business_basic`, `instagram_business_manage_comments`, `instagram_business_manage_messages`.
3. Para receber comentários de **qualquer pessoa** (não só de quem tem função no app), a Meta exige:
   - **Acesso Avançado** nessas permissões, via **App Review**: gravar um vídeo mostrando o fluxo;
   - **Verificação da empresa** (um MEI/CNPJ resolve);
   - app em modo **Live**.

   Isso leva de alguns dias a algumas semanas.
4. Deploy:
   ```bash
   npm i -g wrangler && wrangler login
   wrangler secret put IG_ACCESS_TOKEN
   wrangler secret put IG_USER_ID
   wrangler secret put APP_SECRET
   wrangler secret put VERIFY_TOKEN
   wrangler deploy
   ```
5. No painel da Meta → Webhooks → Instagram: URL = a do worker, Verify Token = o mesmo do passo 4, e assine o campo **comments**.
6. Edite `keywords.json` (palavra, link, mensagem). Dá para ter várias palavras, uma por produto.

Regras da Meta que o worker respeita:
- a DM ("private reply") só pode ser enviada **até 7 dias** depois do comentário;
- é **uma** resposta por comentário;
- não funciona se a conta de quem comentou for de outra empresa com restrições.

## TikTok
O TikTok não tem API para DM automática a partir de comentários. Lá a chamada vira **"link na bio"** (texto pronto em `mensagens_dm.md`), e o link aponta para o mesmo checkout.
