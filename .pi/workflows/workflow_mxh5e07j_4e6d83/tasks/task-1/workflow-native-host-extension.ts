import { registerWorkflowNativeHost } from "/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/src/workflow-native-host-extension.ts";
export default async function (pi) {
  await registerWorkflowNativeHost(pi, {"version":1,"cwd":"/home/amti/AiResearch","agentDir":"/home/amti/.pi-bolt/agent","projectTrusted":false});
}
