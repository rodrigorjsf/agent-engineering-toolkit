import { describe, expect, it } from "vitest";
import { loadOrders } from "../src/index.js";

describe("loadOrders", () => {
  it("is a function", () => {
    expect(typeof loadOrders).toBe("function");
  });
});
