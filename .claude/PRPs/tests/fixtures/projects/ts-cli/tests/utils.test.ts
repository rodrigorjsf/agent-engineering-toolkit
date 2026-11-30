import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { readConfig, writeConfig } from "../src/utils/config.js";

describe("config", () => {
  it("reads back what it wrote", () => {
    const dir = mkdtempSync(join(tmpdir(), "my-cli-"));
    writeConfig(dir, { target: "node20", watch: true });
    expect(readConfig(dir)).toEqual({ target: "node20", watch: true });
  });
});
