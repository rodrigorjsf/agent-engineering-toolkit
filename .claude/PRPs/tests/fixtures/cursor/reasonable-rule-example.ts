import { Router } from "express";

export const health = Router().get("/health", (_request, response) => {
  response.json({ status: "ok" });
});
