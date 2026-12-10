import { openai } from "@ai-sdk/openai";
import { streamText, tool } from "ai";
import { z } from "zod";
import { Kosha, KoshaError } from "@decover/kosha";

const kosha = new Kosha();
const nsName = process.env.KOSHA_NAMESPACE || "cookbook-rag";
const docs = kosha.namespace(nsName);

export async function POST(req: Request) {
  const { messages } = await req.json();

  const result = streamText({
    model: openai("gpt-4o"),
    temperature: 0,
    system:
      "Use searchDocs to find matching passages, then readPage to verify exact wording. Cite every claim inline as [path p.N].",
    messages,
    maxSteps: 4,
    tools: {
      searchDocs: tool({
        description: "Hybrid BM25 + semantic search over indexed documents.",
        parameters: z.object({
          query: z.string(),
          limit: z.number().int().min(1).max(10).default(5),
        }),
        execute: async ({ query, limit }) => {
          try {
            const { hits } = await docs.hybridSearch(query, "emb", { limit });
            return hits.map((h) => ({
              id: h.id,
              path: h.document.path,
              page: h.document.page ?? 1,
              score: h.score,
              snippet: String(h.document.body ?? "").slice(0, 500),
            }));
          } catch (err) {
            return err instanceof KoshaError
              ? { error: err.code, message: err.message }
              : { error: "search_failed", message: String(err) };
          }
        },
      }),
      readPage: tool({
        description: "Read a 1-based page or line slice from a document path.",
        parameters: z.object({
          path: z.string(),
          page: z.number().int().min(1).optional(),
          startLine: z.number().int().min(1).optional(),
          endLine: z.number().int().min(1).optional(),
        }),
        execute: async ({ path, page, startLine, endLine }) => {
          try {
            const body: Record<string, unknown> = { path, field: "body" };
            if (page !== undefined) body.page = page;
            else body.lines = { start: startLine ?? 1, end: endLine ?? 40 };
            return await kosha.request("POST", `/v1/namespaces/${encodeURIComponent(nsName)}/read`, body);
          } catch (err) {
            return err instanceof KoshaError
              ? { error: err.code, message: err.message }
              : { error: "read_failed", message: String(err) };
          }
        },
      }),
    },
  });

  return result.toDataStreamResponse();
}
