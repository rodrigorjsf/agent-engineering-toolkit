import type { Command } from "commander";
import { readConfig } from "../utils/config.js";

export function registerRun(program: Command): void {
  program
    .command("run <script>")
    .description("run a script with the settings from my-cli.json")
    .action((script: string) => {
      const config = readConfig(process.cwd());
      console.log(`running ${script} for ${config.target}`);
    });
}
