import { defineTool } from "@grok/agent-sdk/tools";
import { z } from "zod";

import { apiGet } from "../lib/api.js";

export default defineTool({
  description: "Lê GET /diagnostics/latest da API aiops-telegram.",
  effect: "read",
  inputSchema: z.object({}),
  async execute() {
    const { status, body } = await apiGet("/diagnostics/latest");
    return { httpStatus: status, body };
  },
});
