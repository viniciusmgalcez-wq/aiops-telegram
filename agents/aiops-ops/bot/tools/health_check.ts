import { defineTool } from "@grok/agent-sdk/tools";
import { z } from "zod";

import { apiGet } from "../lib/api.js";

export default defineTool({
  description: "Checa GET /health da API aiops-telegram.",
  effect: "read",
  inputSchema: z.object({}),
  async execute() {
    const { status, body } = await apiGet("/health");
    return { httpStatus: status, body };
  },
});
