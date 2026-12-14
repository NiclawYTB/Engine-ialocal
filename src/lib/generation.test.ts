import { describe, expect, it } from "vitest";
import { DEFAULT_GENERATION_SETTINGS, validateGenerationSettings } from "./generation";

describe("validateGenerationSettings", () => {
  it("accepts the default settings when a prompt is provided", () => {
    expect(validateGenerationSettings({ ...DEFAULT_GENERATION_SETTINGS, prompt: "A mountain landscape" })).toEqual([]);
  });
  it("requires a positive prompt", () => {
    expect(validateGenerationSettings(DEFAULT_GENERATION_SETTINGS)).toContain("Ajoute un prompt positif.");
  });
  it("rejects dimensions that are out of range or not multiples of eight", () => {
    const errors = validateGenerationSettings({ ...DEFAULT_GENERATION_SETTINGS, prompt: "test", width: 513, height: 4096 });
    expect(errors).toHaveLength(2);
  });
  it("rejects invalid steps, CFG and seed", () => {
    const errors = validateGenerationSettings({ ...DEFAULT_GENERATION_SETTINGS, prompt: "test", steps: 0, cfg: 31, seed: "-2" });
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
