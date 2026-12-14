import { describe, expect, it } from "vitest";
import {
  DEFAULT_GENERATION_SETTINGS,
  restoreGenerationSettings,
  validateGenerationSettings,
} from "./generation";

describe("validateGenerationSettings", () => {
  it("accepts the default settings when a prompt is provided", () => {
    expect(validateGenerationSettings({
      ...DEFAULT_GENERATION_SETTINGS,
      prompt: "A mountain landscape",
    })).toEqual([]);
  });

  it("requires a positive prompt", () => {
    expect(validateGenerationSettings(DEFAULT_GENERATION_SETTINGS))
      .toContain("Ajoute un prompt positif.");
  });

  it("rejects dimensions that are out of range or not multiples of eight", () => {
    const errors = validateGenerationSettings({
      ...DEFAULT_GENERATION_SETTINGS,
      prompt: "test",
      width: 513,
      height: 4096,
    });
    expect(errors).toHaveLength(2);
  });

  it("rejects invalid steps, CFG and seed", () => {
    const errors = validateGenerationSettings({
      ...DEFAULT_GENERATION_SETTINGS,
      prompt: "test",
      steps: 0,
      cfg: 31,
      seed: "-2",
    });
    expect(errors).toHaveLength(3);
  });

  it("rejects whitespace-only prompts, non-finite CFG and unsafe integer seeds", () => {
    const errors = validateGenerationSettings({
      ...DEFAULT_GENERATION_SETTINGS,
      prompt: "   ",
      cfg: Number.POSITIVE_INFINITY,
      seed: "9007199254740992",
    });
    expect(errors).toHaveLength(3);
  });
});

describe("restoreGenerationSettings", () => {
  it("restores valid saved values and fills missing values with defaults", () => {
    expect(restoreGenerationSettings({ prompt: "A landscape", width: 1024 })).toEqual({
      ...DEFAULT_GENERATION_SETTINGS,
      prompt: "A landscape",
      width: 1024,
    });
  });

  it("replaces malformed persisted values with safe defaults", () => {
    expect(restoreGenerationSettings({
      prompt: 42,
      negativePrompt: null,
      width: "1024",
      height: 513,
      steps: 0,
      cfg: Number.NaN,
      seed: 1234,
    })).toEqual(DEFAULT_GENERATION_SETTINGS);
  });

  it.each([null, [], "invalid", 42])("handles non-object persisted data: %s", value => {
    expect(restoreGenerationSettings(value)).toEqual(DEFAULT_GENERATION_SETTINGS);
  });

  it("rejects unsafe persisted seeds but preserves a valid seed", () => {
    expect(restoreGenerationSettings({ seed: "9007199254740992" }).seed).toBe("");
    expect(restoreGenerationSettings({ seed: "12345" }).seed).toBe("12345");
  });
});
