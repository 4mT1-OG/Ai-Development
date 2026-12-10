import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { registerWorkflowArtifactTool } from "file:///home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/src/workflow-artifact-extension.ts";

export default function workflowArtifactGeneratedExtension(pi: ExtensionAPI): void {
	registerWorkflowArtifactTool(pi, {
		"runId": "workflow_mxh5e07j_4e6d83",
		"taskId": "task-6",
		"manifestPath": "/home/amti/AiResearch/.pi/workflows/workflow_mxh5e07j_4e6d83/tasks/task-6/source-manifest.json",
		"ledgerPath": "/home/amti/AiResearch/.pi/workflows/workflow_mxh5e07j_4e6d83/tasks/task-6/read-ledger.jsonl",
		"accessMode": "workflow-task",
		"runDir": "/home/amti/AiResearch/.pi/workflows/workflow_mxh5e07j_4e6d83"
	});
}
