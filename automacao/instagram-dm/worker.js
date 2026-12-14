/**
 * Instagram "comente PALAVRA → recebe o link no direct" (Cloudflare Worker, plano grátis).
 *
 * Fluxo: a Meta chama este webhook quando alguém comenta num post/reel da conta.
 * Se o comentário tem uma palavra-chave configurada, o worker:
 *   1) manda uma "private reply" (DM) para quem comentou, com o link;
 *   2) responde o comentário publicamente ("Te mandei no direct! 📩").
 *
 * Variáveis (wrangler secret put ...):
 *   IG_ACCESS_TOKEN   token de longa duração da conta profissional (Instagram API com login do Instagram)
 *   IG_USER_ID        id da conta profissional (o worker ignora comentários dela mesma)
 *   APP_SECRET        segredo do app da Meta (valida a assinatura X-Hub-Signature-256)
 *   VERIFY_TOKEN      texto qualquer, igual ao configurado no painel de webhooks da Meta
 * Configuração das palavras-chave: arquivo keywords.json (embutido no deploy).
 * KV opcional "SENT": evita mandar duas vezes para o mesmo comentário.
 */
import KEYWORDS from "./keywords.json";

const API = "https://graph.instagram.com/v21.0";

function norm(s) {
  return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toUpperCase();
}

async function validSignature(request, body, secret) {
  const sig = request.headers.get("x-hub-signature-256") || "";
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(body));
  const hex = [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return sig === `sha256=${hex}`;
}

function pick(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

async function handleComment(v, env) {
  const commentId = v.id;
  const text = norm(v.text);
  if (!commentId || (v.from && v.from.id === env.IG_USER_ID)) return;
  const rule = KEYWORDS.find((k) => text.split(/[^A-Z0-9]+/).includes(norm(k.keyword)));
  if (!rule) return;
  if (env.SENT && (await env.SENT.get(commentId))) return;

  const name = (v.from && v.from.username) ? `@${v.from.username}` : "";
  const dm = rule.dm.replaceAll("{{NOME}}", name).replaceAll("{{LINK}}", rule.link);
  const r1 = await fetch(`${API}/${env.IG_USER_ID}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${env.IG_ACCESS_TOKEN}` },
    body: JSON.stringify({ recipient: { comment_id: commentId }, message: { text: dm } }),
  });
  console.log("private reply", commentId, r1.status, await r1.text());

  if (rule.public_replies && rule.public_replies.length) {
    const r2 = await fetch(`${API}/${commentId}/replies`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${env.IG_ACCESS_TOKEN}` },
      body: JSON.stringify({ message: pick(rule.public_replies) }),
    });
    console.log("public reply", commentId, r2.status);
  }
  if (env.SENT) await env.SENT.put(commentId, "1", { expirationTtl: 60 * 60 * 24 * 30 });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (request.method === "GET") {
      // verificação do webhook pela Meta
      if (url.searchParams.get("hub.mode") === "subscribe" && url.searchParams.get("hub.verify_token") === env.VERIFY_TOKEN) {
        return new Response(url.searchParams.get("hub.challenge"));
      }
      return new Response("ok");
    }
    const body = await request.text();
    if (!(await validSignature(request, body, env.APP_SECRET))) return new Response("bad signature", { status: 401 });
    const data = JSON.parse(body);
    const jobs = [];
    for (const entry of data.entry || []) {
      for (const ch of entry.changes || []) {
        if (ch.field === "comments" && ch.value) jobs.push(handleComment(ch.value, env));
      }
    }
    ctx.waitUntil(Promise.allSettled(jobs));
    return new Response("EVENT_RECEIVED");
  },
};
