import { describe, expect, it } from "vitest";
import { initialReadiness } from "./readiness";

describe("camera readiness stub", () => {
  it("starts not ready", () => {
    const r = initialReadiness();
    expect(r.ready).toBe(false);
    expect(r.issues).toContain("no_device");
  });
});