import { describe, expect, it } from "vitest";
import { detailFromError } from "./errorDetail";

describe("detailFromError", () => {
  it("reads string detail", () => {
    expect(detailFromError({ detail: "Неверный логин или пароль" }, "fallback")).toBe(
      "Неверный логин или пароль",
    );
  });

  it("reads first pydantic validation message", () => {
    expect(
      detailFromError(
        { detail: [{ msg: "String should have at least 1 character", type: "string_too_short" }] },
        "fallback",
      ),
    ).toBe("String should have at least 1 character");
  });

  it("falls back when detail is missing", () => {
    expect(detailFromError({ oops: true }, "fallback")).toBe("fallback");
  });
});
