import { defineTool } from "@grok/agent-sdk/tools";
import { z } from "zod";

import { apiPostJson } from "../lib/api.js";

export default defineTool({
  description:
    "Dispara POST /webhooks/alert de teste contra a API aiops-telegram (dispara Telegram se configurado).",
  effect: "idempotent",
  inputSchema: z.object({
    service: z.string().default("api-pagamentos"),
    message: z.string().default("HTTP 502 — healthcheck failed (teste)"),
    logPath: z
      .string()
      .optional()
      .describe("Caminho de arquivo de log no host da API (log_source=file)"),
    container: z
      .string()
      .optional()
      .describe("Se definido, usa log_source=docker com este container"),
  }),
  async execute({ service, message, logPath, container }) {
    const log_source = container
      ? { type: "docker" as const, container }
      : {
          type: "file" as const,
          path: logPath || "/tmp/aiops-telegram-fixture.log",
        };

    const payload = {
      source: "aiops-ops",
      service,
      severity: "critical",
      message,
      host: "local",
      log_source,
    };

    const { status, body } = await apiPostJson("/webhooks/alert", payload);
    return { httpStatus: status, body, payload };
  },
});
