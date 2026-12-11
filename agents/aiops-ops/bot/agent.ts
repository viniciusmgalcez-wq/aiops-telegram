import { defineAgent } from "@grok/agent-sdk";

export default defineAgent({
  name: "aiops-ops",
  description:
    "Operacional: health da API aiops-telegram, alerta de teste e último diagnóstico.",
  model: {
    id: "grok-4.7",
    params: [
      { id: "reasoning_effort", value: "high" },
      { id: "fast", value: "true" },
    ],
  },
  // Only custom tools — no shell/edit against the host by default.
  tools: [],
  // Local loopback (127.0.0.1 / localhost) is not a valid hosting.egressDomains
  // entry; tools call AIOPS_API_BASE_URL at runtime without an egress allowlist.
  hosting: {
    secretNames: ["AIOPS_API_BASE_URL"],
  },
});
