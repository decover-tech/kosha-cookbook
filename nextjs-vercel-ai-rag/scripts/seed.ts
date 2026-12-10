import { Kosha, NATURAL_LANGUAGE_SCHEMA } from "@decover/kosha";

const kosha = new Kosha();
const nsName = process.env.KOSHA_NAMESPACE || "cookbook-rag";
const docs = kosha.namespace(nsName, { types: { path: "keyword", category: "keyword" } });

const models = await kosha.listEmbeddingModels();
const hasMiniLm = models.some((m) => m.model === "all-minilm-l6-v2@1");

await docs.create({
  schema: {
    ...NATURAL_LANGUAGE_SCHEMA,
    ...(hasMiniLm
      ? {
          fields: {
            emb: {
              embedding: { model: "all-minilm-l6-v2@1", dims: 384, provider: "onnx" },
            },
          },
        }
      : {}),
  },
});

const sampleDocs = [
  {
    id: "msa-01",
    path: "/contracts/acme-msa.pdf",
    category: "legal",
    title: "Master Services Agreement",
    body: [
      "Page 1: Scope of Services and Enterprise Support Terms.",
      "\f",
      "Page 2: Limitation of Liability. Aggregate liability is capped at 12 months of fees paid.",
      "\f",
      "Page 3: Termination requires 30 days written notice prior to renewal.",
    ].join(""),
  },
  {
    id: "sec-01",
    path: "/policies/breach.md",
    category: "security",
    title: "Security Incident & Breach Notification Policy",
    body: "Page #sec-oncall within 1 hour. Notify enterprise customers within 24 hours. File regulatory notice within 72 hours.",
  },
].map((d) => (hasMiniLm ? { ...d, emb: `${d.title}\n${d.body}` } : d));

await docs.upsert(sampleDocs);
console.log(`Seeded ${sampleDocs.length} documents into ${nsName} (native embeddings: ${hasMiniLm})`);
