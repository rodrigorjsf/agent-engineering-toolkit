import { Command } from "commander";
import { describe, expect, it } from "vitest";
import { registerRun } from "../src/commands/run.js";

describe("run command", () => {
  it("registers a run command that takes a script name", () => {
    const program = new Command();
    registerRun(program);
    expect(program.commands.map((command) => command.name())).toContain("run");
  });
});
