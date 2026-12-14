export interface GenerationSettings {
  prompt: string;
  negativePrompt: string;
  width: number;
  height: number;
  steps: number;
  cfg: number;
  seed: string;
}

export const DEFAULT_GENERATION_SETTINGS: GenerationSettings = {
  prompt: "",
  negativePrompt: "",
  width: 512,
  height: 512,
  steps: 20,
  cfg: 7,
  seed: "",
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isDimension(value: unknown): value is number {
  return typeof value === "number"
    && Number.isInteger(value)
    && value >= 64
    && value <= 2048
    && value % 8 === 0;
}

function isSeed(value: unknown): value is string {
  const seed = typeof value === "string" ? value.trim() : "";
  return typeof value === "string"
    && (seed === "" || (/^\d+$/.test(seed) && Number.isSafeInteger(Number(seed))));
}

/** Restores untrusted localStorage data without allowing malformed values into React state. */
export function restoreGenerationSettings(value: unknown): GenerationSettings {
  const saved = isRecord(value) ? value : {};

  return {
    prompt: typeof saved.prompt === "string" ? saved.prompt : DEFAULT_GENERATION_SETTINGS.prompt,
    negativePrompt: typeof saved.negativePrompt === "string"
      ? saved.negativePrompt
      : DEFAULT_GENERATION_SETTINGS.negativePrompt,
    width: isDimension(saved.width) ? saved.width : DEFAULT_GENERATION_SETTINGS.width,
    height: isDimension(saved.height) ? saved.height : DEFAULT_GENERATION_SETTINGS.height,
    steps: typeof saved.steps === "number" && Number.isInteger(saved.steps)
      && saved.steps >= 1 && saved.steps <= 100
      ? saved.steps
      : DEFAULT_GENERATION_SETTINGS.steps,
    cfg: typeof saved.cfg === "number" && Number.isFinite(saved.cfg)
      && saved.cfg >= 0 && saved.cfg <= 30
      ? saved.cfg
      : DEFAULT_GENERATION_SETTINGS.cfg,
    seed: isSeed(saved.seed) ? saved.seed : DEFAULT_GENERATION_SETTINGS.seed,
  };
}

export function validateGenerationSettings(settings: GenerationSettings): string[] {
  const errors: string[] = [];
  if (typeof settings.prompt !== "string" || !settings.prompt.trim()) {
    errors.push("Ajoute un prompt positif.");
  }
  for (const [name, value] of [["Largeur", settings.width], ["Hauteur", settings.height]] as const) {
    if (!isDimension(value)) {
      errors.push(`${name} : choisis une valeur entre 64 et 2048, multiple de 8.`);
    }
  }
  if (typeof settings.steps !== "number" || !Number.isInteger(settings.steps)
    || settings.steps < 1 || settings.steps > 100) {
    errors.push("Les steps doivent être compris entre 1 et 100.");
  }
  if (typeof settings.cfg !== "number" || !Number.isFinite(settings.cfg)
    || settings.cfg < 0 || settings.cfg > 30) {
    errors.push("Le CFG doit être compris entre 0 et 30.");
  }
  if (!isSeed(settings.seed)) {
    errors.push("La seed doit être un entier positif valide ou rester vide.");
  }
  return errors;
}
