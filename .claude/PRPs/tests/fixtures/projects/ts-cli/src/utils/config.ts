import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export interface Config {
  target: string;
  watch: boolean;
}

export function readConfig(dir: string): Config {
  return JSON.parse(readFileSync(join(dir, "my-cli.json"), "utf8")) as Config;
}

export function writeConfig(dir: string, config: Config): void {
  writeFileSync(join(dir, "my-cli.json"), JSON.stringify(config, null, 2));
}
