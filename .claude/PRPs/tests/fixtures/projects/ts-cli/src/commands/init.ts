import type { Command } from "commander";
import { writeConfig } from "../utils/config.js";

export function registerInit(program: Command): void {
  program
    .command("init")
    .description("write a default my-cli.json in the current directory")
    .action(() => writeConfig(process.cwd(), { target: "node20", watch: false }));
}
