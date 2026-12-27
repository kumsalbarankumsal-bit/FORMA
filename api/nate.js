/* Nate'in sunucu bağlantısı. Anahtar yalnız burada, Vercel ortam değişkeninde durur (ANTHROPIC_API_KEY); tarayıcıya hiç gitmez.
   Yalnız eşitleme hesabı olan cihazlar kullanabilir ve hesap başına günlük sınır vardır: adres herkese açık, fatura değil.
   POST { k, mesajlar:[{role, content}] } → { metin } ya da { tip } */
import Anthropic from "@anthropic-ai/sdk";
const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOK = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
const redis = async (...k) => { const r = await fetch(URL_, { method: "POST", headers: { Authorization: `Bearer ${TOK}` }, body: JSON.stringify(k) }); const j = await r.json(); if (j.error) throw new Error(j.error); return j.result; };
const gecerli = (k) => typeof k === "string" && /^[A-Za-z0-9-]{12,64}$/.test(k);
const GUNLUK = Number(process.env.NATE_GUNLUK_SINIR) || 60, UZUN = 60000;
export const config = { maxDuration: 60 };

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") return res.status(405).end();
  if (!process.env.ANTHROPIC_API_KEY || !URL_ || !TOK) return res.status(503).json({ tip: "kurulu_degil" });
  let b; try { b = typeof req.body === "string" ? JSON.parse(req.body) : req.body || {}; } catch (e) { return res.status(400).json({ tip: "istek" }); }
  const l = Array.isArray(b.mesajlar) ? b.mesajlar : [];
  const temiz = l.length > 0 && l.length <= 40 && l.every((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && m.content.trim()) && l[l.length - 1].role === "user";
  if (!gecerli(b.k)) return res.status(401).json({ tip: "hesap" });
  if (!temiz) return res.status(400).json({ tip: "istek" });
  if (l.reduce((s, m) => s + m.content.length, 0) > UZUN) return res.status(413).json({ tip: "uzun" });
  try {
    if (!(await redis("EXISTS", `forma:t:${b.k}`))) return res.status(401).json({ tip: "hesap" });
    const an = `forma:nate:${b.k}:${new Date().toISOString().slice(0, 10)}`;
    const n = Number(await redis("INCR", an)); if (n === 1) await redis("EXPIRE", an, "172800");
    if (n > GUNLUK) return res.status(429).json({ tip: "gunluk" });
    const istemci = new Anthropic({ timeout: 52000, maxRetries: 0 });
    const y = await istemci.beta.messages.create({ model: "claude-opus-5-6", max_tokens: 16000, output_config: { effort: "low" }, betas: ["server-side-fallback-2026-07-01"], fallbacks: "default",
      messages: l.map((m) => ({ role: m.role, content: m.content })) });
    if (y.stop_reason === "refusal") return res.status(422).json({ tip: "ret" });
    const metin = y.content.filter((q) => q.type === "text").map((q) => q.text).join("\n").trim();
    return metin ? res.json({ metin }) : res.status(502).json({ tip: "bos" });
  } catch (e) {
    if (e instanceof Anthropic.APIConnectionTimeoutError) return res.status(504).json({ tip: "zaman" });
    if (e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError) return res.status(503).json({ tip: "anahtar" });
    if (e instanceof Anthropic.RateLimitError) return res.status(429).json({ tip: "rate_limit_error" });
    if (e instanceof Anthropic.APIError) return res.status(e.status || 502).json({ tip: e.status === 529 ? "overloaded_error" : "api" });
    return res.status(500).json({ tip: "sunucu" });
  }
}
