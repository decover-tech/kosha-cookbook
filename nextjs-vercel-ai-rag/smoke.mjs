import assert from "node:assert/strict";
import { Kosha, NATURAL_LANGUAGE_SCHEMA } from "@decover/kosha";

const kosha = new Kosha();
const nsName = `cookbook-rag-smoke-${Date.now()}`;
const docs = kosha.namespace(nsName, { types: { path: "keyword", emb: "vector" } });

try {
  await docs.create({ schema: NATURAL_LANGUAGE_SCHEMA });
  await docs.upsert([
    {
      id: "msa-01",
      path: "/contracts/acme-msa.pdf",
      title: "Master Services Agreement",
      body: "Page 1: Scope.\fPage 2: Aggregate liability is capped at 12 months of fees.\fPage 3: 30 days notice.",
      emb: [0.9, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    },
    {
      id: "sec-01",
      path: "/policies/breach.md",
      title: "Breach Notification Policy",
      body: "Notify enterprise customers within 24 hours and regulators within 72 hours.",
      emb: [0.1, 0.9, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    },
  ]);

  const { hits } = await docs.hybridSearch("liability cap", "emb", {
    vector: [0.9, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    limit: 2,
  });
  assert.equal(hits[0]?.id, "msa-01", "expected msa-01 as top hybrid hit");

  const page2 = await kosha.request("POST", `/v1/namespaces/${nsName}/read`, {
    path: "/contracts/acme-msa.pdf",
    field: "body",
    page: 2,
  });
  assert.match(String(page2.text), /12 months/, "expected ranged page 2 excerpt");
  assert.equal(page2.total_pages, 3);
  console.log("nextjs-vercel-ai-rag smoke ok:", { topHit: hits[0].id, page2: page2.text });
} finally {
  await kosha.request("DELETE", `/v1/namespaces/${nsName}`).catch(() => {});
}
