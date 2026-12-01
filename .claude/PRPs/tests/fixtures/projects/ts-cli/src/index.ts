import { Command } from "commander";
import { registerInit } from "./commands/init.js";
import { registerRun } from "./commands/run.js";

const program = new Command().name("my-cli").version("0.4.0");
registerInit(program);
registerRun(program);
program.parse();
