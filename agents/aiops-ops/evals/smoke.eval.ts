import { defineEval } from "@grok/agent-sdk/evals";

export default defineEval({
  tags: ["smoke"],
  cases: [
    {
      id: "health",
      async test(t) {
        await t.send("Verifique se a API aiops-telegram está saudável.");
        t.succeeded();
        t.calledTool("health_check");
      },
    },
  ],
});
