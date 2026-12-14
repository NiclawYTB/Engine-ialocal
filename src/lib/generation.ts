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
export function validateGenerationSettings(settings: GenerationSettings): string[] {
  const errors: string[] = [];
  if (!settings.prompt.trim()) errors.push("Ajoute un prompt positif.");
  for (const [name, value] of [["Largeur", settings.width], ["Hauteur", settings.height]] as const) {
    if (!Number.isInteger(value) || value < 64 || value > 2048 || value % 8 !== 0) {
      errors.push(`${name} : choisis une valeur entre 64 et 2048, multiple de 8.`);
    }
  }
  if (!Number.isInteger(settings.steps) || settings.steps < 1 || settings.steps > 100) {
    errors.push("Les steps doivent être compris entre 1 et 100.");
  }
  if (!Number.isFinite(settings.cfg) || settings.cfg < 0 || settings.cfg > 30) {
    errors.push("Le CFG doit être compris entre 0 et 30.");
  }
  if (settings.seed.trim() && (!/^\d+$/.test(settings.seed.trim()) || !Number.isSafeInteger(Number(settings.seed)))) {
    errors.push("La seed doit être un entier positif valide ou rester vide.");
  }
  return errors;
}
