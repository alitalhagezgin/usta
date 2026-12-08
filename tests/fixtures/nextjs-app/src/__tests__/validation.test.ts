import { describe, expect, it } from "vitest";
import { createTaskSchema, loginSchema } from "@/lib/validation";

describe("createTaskSchema", () => {
  it("trims the title", () => {
    const result = createTaskSchema.parse({ title: "  Buy milk  " });
    expect(result.title).toBe("Buy milk");
  });

  it("rejects an empty title", () => {
    expect(createTaskSchema.safeParse({ title: "   " }).success).toBe(false);
  });
});

describe("loginSchema", () => {
  it("requires a valid email", () => {
    expect(loginSchema.safeParse({ email: "nope", password: "long-enough" }).success).toBe(false);
  });
});
