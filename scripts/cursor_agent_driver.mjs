#!/usr/bin/env node
import { createInterface } from "node:readline";
import { homedir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const DEFAULT_SDK = join(homedir(), ".cursor-workflows/kit/node_modules/@cursor/sdk/dist/esm/index.js");

const { values } = parseArgs({
  options: {
    sdk: { type: "string", default: DEFAULT_SDK },
    model: { type: "string", default: "composer-2.5" },
    "setting-source": { type: "string", multiple: true, default: ["project", "plugins"] },
    "disallow-tool": { type: "string", multiple: true, default: [] },
  },
});

const emit = (event) => process.stdout.write(`${JSON.stringify(event)}\n`);

const failedToolCalls = [];
const usage = { inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0 };

function summarizeFailure(update) {
  const args = update.toolCall?.args ?? {};
  return {
    tool_name: update.toolCall?.type ?? "unknown",
    tool_use_id: update.callId,
    tool_input: { command: args.command, file_path: args.path ?? args.file_path },
  };
}

function onDelta({ update }) {
  if (update.type === "tool-call-completed" && update.toolCall?.result?.status === "error") {
    failedToolCalls.push(summarizeFailure(update));
  }
  if (update.type === "turn-ended" && update.usage) {
    for (const key of Object.keys(usage)) usage[key] += update.usage[key] ?? 0;
  }
}

const { Agent } = await import(pathToFileURL(values.sdk).href);

const agent = await Agent.create({
  model: { id: values.model },
  disallowedTools: values["disallow-tool"],
  local: { cwd: process.cwd(), settingSources: values["setting-source"] },
});

let exitCode = 0;
const lines = createInterface({ input: process.stdin });
for await (const line of lines) {
  if (!line.trim()) continue;
  const text = JSON.parse(line).message.content;
  failedToolCalls.length = 0;
  const run = await agent.send(text, { onDelta });
  const answer = await run.wait();
  const finished = answer.status === "finished";
  if (!finished) exitCode = 1;
  emit({
    type: "result",
    is_error: !finished,
    result: finished ? (answer.result ?? "") : `run ${answer.status}: ${answer.error?.message ?? "no detail"}`,
    usage: { ...usage },
    permission_denials: [...failedToolCalls],
  });
}

await agent[Symbol.asyncDispose]().catch(() => {});
process.exit(exitCode);
