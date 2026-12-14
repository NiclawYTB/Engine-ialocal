import { useEffect, useMemo, useState } from "react";
import { invoke } from "@tauri-apps/api/core";
import {
  Activity, AlertCircle, ArrowUpRight, Check, ChevronDown,
  CircleHelp, Cpu, Gauge, History, ImagePlus, Layers3, LoaderCircle,
  Monitor, Network, Palette, RefreshCw, Settings2, ShieldCheck, Sparkles, Wifi, X,
} from "lucide-react";
import {
  DEFAULT_GENERATION_SETTINGS,
  restoreGenerationSettings,
  validateGenerationSettings,
  type GenerationSettings,
} from "./lib/generation";
import { validateLoopbackUrl, type RuntimeStatus } from "./lib/runtime";
import { resolveTheme, type ThemePreference } from "./lib/theme";

type Page = "overview" | "generate" | "models" | "gallery" | "history" | "settings";
const NAV: { id: Page; label: string; icon: typeof Gauge }[] = [
  { id: "overview", label: "Vue d'ensemble", icon: Gauge },
  { id: "generate", label: "Génération", icon: Sparkles },
  { id: "models", label: "Modèles", icon: Layers3 },
  { id: "gallery", label: "Galerie", icon: ImagePlus },
  { id: "history", label: "Historique", icon: History },
  { id: "settings", label: "Paramètres", icon: Settings2 },
];
const DEFAULT_SERVER = "http://127.0.0.1:8188";
function readServer(): string {
  try {
    const saved = localStorage.getItem("localai.serverUrl");
    return saved ? validateLoopbackUrl(saved) : DEFAULT_SERVER;
  } catch {
    return DEFAULT_SERVER;
  }
}
function readGeneration(): GenerationSettings {
  try {
    const saved = localStorage.getItem("localai.generationSettings");
    return saved ? restoreGenerationSettings(JSON.parse(saved)) : DEFAULT_GENERATION_SETTINGS;
  } catch {
    return DEFAULT_GENERATION_SETTINGS;
  }
}
function readTheme(): ThemePreference {
  try {
    const saved = localStorage.getItem("localai.theme");
    return saved === "light" || saved === "system" ? saved : "dark";
  } catch {
    return "dark";
  }
}
function PageTitle({ eyebrow, title, description }: { eyebrow: string; title: string; description: string }) {
  return <section className="welcome"><div><div className="eyebrow">— {eyebrow}</div><h1>{title}<span>.</span></h1><p>{description}</p></div><div className="build-chip"><i/>Desktop preview <b>0.1.0</b></div></section>;
}
function EmptyState({ icon: Icon, title, description }: { icon: typeof ImagePlus; title: string; description: string }) {
  return <div className="empty large-empty"><Icon/><b>{title}</b><span>{description}</span></div>;
}
export default function App() {
  const [page, setPage] = useState<Page>("overview");
  const [serverUrl, setServerUrl] = useState(readServer);
  const [status, setStatus] = useState<RuntimeStatus | null>(null);
  const [error, setError] = useState("");
  const [checking, setChecking] = useState(false);
  const [details, setDetails] = useState(false);
  const [settings, setSettings] = useState<GenerationSettings>(readGeneration);
  const [savedNotice, setSavedNotice] = useState("");
  const [theme, setTheme] = useState<ThemePreference>(readTheme);
  useEffect(() => {
    const systemPreference = window.matchMedia("(prefers-color-scheme: dark)");
    const applyTheme = () => {
      const resolved = resolveTheme(theme, systemPreference.matches);
      document.documentElement.dataset.theme = resolved;
      document.documentElement.style.colorScheme = resolved;
    };
    applyTheme();
    if (theme !== "system") return;
    systemPreference.addEventListener("change", applyTheme);
    return () => systemPreference.removeEventListener("change", applyTheme);
  }, [theme]);
  const normalized = useMemo(() => { try { return validateLoopbackUrl(serverUrl); } catch { return ""; } }, [serverUrl]);
  const generationErrors = validateGenerationSettings(settings);
  const current = NAV.find(item => item.id === page)!;

  async function checkRuntime() {
    setError(""); setStatus(null);
    let safe: string;
    try { safe = validateLoopbackUrl(serverUrl); }
    catch (e) { setError(e instanceof Error ? e.message : "Adresse invalide."); return; }
    setChecking(true);
    try {
      const result = await invoke<RuntimeStatus>("check_runtime", { serverUrl: safe });
      setStatus(result);
      try { localStorage.setItem("localai.serverUrl", safe); } catch { /* Optional browser storage. */ }
    } catch (e) { setError(typeof e === "string" ? e : "Impossible de contacter le runtime local."); }
    finally { setChecking(false); }
  }
  function update<K extends keyof GenerationSettings>(key: K, value: GenerationSettings[K]) {
    setSettings(previous => ({ ...previous, [key]: value }));
    setSavedNotice("");
  }
  function saveGenerationSettings() {
    try {
      localStorage.setItem("localai.generationSettings", JSON.stringify(settings));
      setSavedNotice("Paramètres enregistrés sur cet appareil.");
    } catch { setSavedNotice("Impossible d'enregistrer les paramètres dans le stockage local."); }
  }
  function saveTheme(value: string) {
    const preference: ThemePreference = value === "light" || value === "system" ? value : "dark";
    setTheme(preference);
    try { localStorage.setItem("localai.theme", preference); } catch { /* Optional browser storage. */ }
  }

  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Sparkles size={19}/></div><div><b>LOCALAI</b><span>ENGINE</span></div></div>
      <div className="side-label">ESPACE DE TRAVAIL</div>
      <nav>{NAV.slice(0, 4).map(item => { const Icon = item.icon; return <button key={item.id} className={`nav ${page === item.id ? "active" : ""}`} onClick={() => setPage(item.id)}><Icon/>{item.label}{item.id === "generate" && <small>Preview</small>}</button>; })}</nav>
      <div className="side-label system-label">SYSTÈME</div>
      <nav>{NAV.slice(4).map(item => { const Icon = item.icon; return <button key={item.id} className={`nav ${page === item.id ? "active" : ""}`} onClick={() => setPage(item.id)}><Icon/>{item.label}</button>; })}</nav>
      <div className="side-bottom"><div className="local-card"><ShieldCheck/><div><b>Traitement local</b><span>Aucun envoi cloud configuré</span></div></div><div className="version"><span>DESKTOP PREVIEW</span><span>v0.1.0</span></div></div>
    </aside>
    <main>
      <header><div className="crumb">Workspace <i>/</i> <b>{current.label}</b></div><div className="top-right"><span className="local-mode"><i/>MODE LOCAL</span><div className="avatar">N</div></div></header>
      <div className="page">
        {page === "overview" && <>
          <PageTitle eyebrow="LOCAL IMAGE WORKSPACE" title="Ton studio IA" description="Génère, organise et garde le contrôle. Tout reste sur ta machine."/>
          <section className="metrics">
            <article><label>RUNTIME COMFYUI <Network/></label><strong>{status ? "Connecté" : "Non vérifié"}</strong><p><i className={status ? "ok" : ""}/>{status ? "Réponse reçue du runtime" : "Connexion à vérifier"}</p></article>
            <article><label>GPU / VRAM <Cpu/></label><strong className="muted">Non renseigné</strong><p><i/>Aucune télémétrie disponible</p></article>
            <article><label>GÉNÉRATIONS <Palette/></label><strong className="muted">—</strong><p><i/>Aucun historique connecté</p></article>
            <article><label>FILE D'ATTENTE <Activity/></label><strong className="muted">—</strong><p><i/>File non implémentée</p></article>
          </section>
          <section className="columns">
            <article className="panel">
              <div className="panel-head"><div><label>01 / CONNEXION</label><h2>Runtime local</h2><p>Vérifie que ComfyUI répond sur ton PC.</p></div><div className="panel-icon"><Wifi/></div></div>
              <label className="field-label" htmlFor="server">ADRESSE DU SERVEUR</label>
              <div className="input-wrap"><Network/><input id="server" value={serverUrl} onChange={e => { setServerUrl(e.target.value); setStatus(null); setError(""); }} spellCheck={false}/>{normalized ? <Check className="input-check"/> : <AlertCircle className="input-check"/>}</div>
              <div className="hint">Seules les adresses loopback (localhost, 127.0.0.1, ::1) sont autorisées.</div>
              {error && <div className="feedback error"><X/>{error}</div>}
              {status && <div className="feedback success"><Check/>ComfyUI répond. Informations reçues depuis son endpoint système.</div>}
              <div className="actions"><button className="primary" onClick={checkRuntime} disabled={checking || !normalized}>{checking ? <LoaderCircle className="spin"/> : <Wifi/>}{checking ? "Vérification..." : "Tester la connexion"}{!checking && <ArrowUpRight/>}</button><span><ShieldCheck/>Local uniquement</span></div>
              {status && <div className="details"><button onClick={() => setDetails(v => !v)}>{details ? "Masquer les détails" : "Voir les informations reçues"}<ChevronDown className={details ? "rotated" : ""}/></button>{details && <pre>{JSON.stringify(status.details, null, 2)}</pre>}</div>}
            </article>
            <article className="panel"><div className="panel-head"><div><label>02 / ESPACE DE TRAVAIL</label><h2>Accès rapide</h2><p>Les espaces disponibles dans cette version.</p></div><div className="panel-icon purple"><Sparkles/></div></div>
              <div className="readiness">
                <button onClick={() => setPage("generate")}><Sparkles/><section><b>Préparer une génération</b><span>Prompts et paramètres éditables</span></section><ArrowUpRight/></button>
                <button onClick={() => setPage("models")}><Layers3/><section><b>Bibliothèque de modèles</b><span>Page en attente de connexion au runtime</span></section><ArrowUpRight/></button>
                <button onClick={() => setPage("gallery")}><ImagePlus/><section><b>Galerie locale</b><span>Affichage disponible après intégration</span></section><ArrowUpRight/></button>
              </div><div className="note"><CircleHelp/>Aucune génération ni donnée GPU n'est simulée.</div>
            </article>
          </section>
          <section className="columns lower"><article className="panel"><div className="panel-head"><div><label>03 / ACTIVITÉ</label><h2>Activité récente</h2></div><small className="empty-label">AUCUNE DONNÉE</small></div><EmptyState icon={ImagePlus} title="Ton historique apparaîtra ici" description="Aucune génération enregistrée par l'application."/></article>
            <article className="panel"><div className="panel-head"><div><label>04 / ENVIRONNEMENT</label><h2>Configuration locale</h2></div><Monitor/></div><div className="sysrow"><span>Application</span><b>LocalAI Engine Desktop</b></div><div className="sysrow"><span>Runtime UI</span><b>Tauri 2 · React</b></div><div className="sysrow"><span>Serveur configuré</span><b className="mono">{normalized || "Adresse invalide"}</b></div><div className="sysrow"><span>Backend GPU</span><b className="amber">Non validé</b></div><button className="refresh" onClick={checkRuntime} disabled={checking || !normalized}><RefreshCw/>Actualiser le statut</button></article>
          </section>
        </>}
        {page === "generate" && <>
          <PageTitle eyebrow="CRÉATION / CONFIGURATION" title="Nouvelle génération" description="Prépare les paramètres de ton image. L'exécution sera activée avec l'adaptateur de workflow."/>
          <section className="columns generation-layout">
            <article className="panel"><div className="panel-head"><div><label>01 / PROMPTS</label><h2>Description de l'image</h2><p>Décris ce que tu souhaites obtenir.</p></div><div className="panel-icon purple"><Sparkles/></div></div>
              <label className="field-label" htmlFor="prompt">PROMPT POSITIF</label><textarea id="prompt" className="prompt-input" value={settings.prompt} onChange={e => update("prompt", e.target.value)} placeholder="Ex. : paysage de montagne au coucher du soleil, lumière cinématique..."/>
              <label className="field-label spaced" htmlFor="negative">PROMPT NÉGATIF</label><textarea id="negative" className="prompt-input negative-input" value={settings.negativePrompt} onChange={e => update("negativePrompt", e.target.value)} placeholder="Éléments à éviter (facultatif)..."/>
              <div className="note"><CircleHelp/>Les prompts sont conservés localement quand tu enregistres les paramètres.</div>
            </article>
            <article className="panel"><div className="panel-head"><div><label>02 / PARAMÈTRES</label><h2>Réglages de génération</h2><p>Valeurs éditables et validées côté interface.</p></div><div className="panel-icon"><Settings2/></div></div>
              <div className="form-grid">
                <label>Largeur (px)<input type="number" min="64" max="2048" step="8" value={settings.width} onChange={e => update("width", Number(e.target.value))}/></label>
                <label>Hauteur (px)<input type="number" min="64" max="2048" step="8" value={settings.height} onChange={e => update("height", Number(e.target.value))}/></label>
                <label>Steps<input type="number" min="1" max="100" value={settings.steps} onChange={e => update("steps", Number(e.target.value))}/></label>
                <label>CFG scale<input type="number" min="0" max="30" step="0.5" value={settings.cfg} onChange={e => update("cfg", Number(e.target.value))}/></label>
                <label className="full-field">Seed (facultatif)<input type="text" inputMode="numeric" placeholder="Aléatoire si vide" value={settings.seed} onChange={e => update("seed", e.target.value)}/></label>
              </div>
              <div className="resolution-preview"><span>Résolution sélectionnée</span><b>{settings.width} × {settings.height}</b><small>{(settings.width * settings.height / 1_000_000).toFixed(2)} mégapixels</small></div>
              {generationErrors.length > 0 && <div className="validation-list">{generationErrors.map(item => <p key={item}><AlertCircle/>{item}</p>)}</div>}
              {savedNotice && <div className="feedback success"><Check/>{savedNotice}</div>}
              <div className="actions wrap-actions"><button className="primary" onClick={saveGenerationSettings} disabled={generationErrors.length > 0}><Check/>Enregistrer les paramètres</button><button className="secondary" onClick={() => { setSettings(DEFAULT_GENERATION_SETTINGS); setSavedNotice(""); }}><RefreshCw/>Réinitialiser</button></div>
              <div className="execution-notice"><AlertCircle/><div><b>Génération non connectée</b><span>Le runtime actuel accepte des workflows ComfyUI exportés en API. L'interface ne possède pas encore de convertisseur de ces réglages vers un workflow. Aucun lancement fictif n'est proposé.</span></div></div>
              <button className="primary disabled-action" disabled title="En attente de l'adaptateur de workflow"><Sparkles/>Générer une image — bientôt disponible</button>
            </article>
          </section>
        </>}
        {page === "models" && <><PageTitle eyebrow="BIBLIOTHÈQUE" title="Modèles" description="Gestion des checkpoints, LoRA et VAE locaux."/><section className="panel"><EmptyState icon={Layers3} title="Gestionnaire de modèles non connecté" description="La découverte et l'import seront branchés sur le stockage réel de ComfyUI. Aucun modèle n'est inventorié pour le moment."/></section></>}
        {page === "gallery" && <><PageTitle eyebrow="MÉDIATHÈQUE" title="Galerie" description="Retrouve les images créées sur cette machine."/><section className="panel"><EmptyState icon={ImagePlus} title="Aucune image à afficher" description="La galerie sera alimentée par les fichiers générés et leur métadonnées locales."/></section></>}
        {page === "history" && <><PageTitle eyebrow="JOURNAL" title="Historique" description="Consulte les générations passées et leurs paramètres."/><section className="panel"><EmptyState icon={History} title="Historique non disponible" description="L'enregistrement des tâches et des prompts sera ajouté avec la file de génération persistante."/></section></>}
        {page === "settings" && <><PageTitle eyebrow="APPLICATION" title="Paramètres" description="Configure la connexion et les préférences de l'application."/>
          <section className="columns"><article className="panel"><div className="panel-head"><div><label>01 / RUNTIME</label><h2>Connexion ComfyUI</h2><p>Adresse du serveur local uniquement.</p></div><div className="panel-icon"><Network/></div></div><label className="field-label" htmlFor="settings-server">ADRESSE DU SERVEUR</label><div className="input-wrap"><Network/><input id="settings-server" value={serverUrl} onChange={e => { setServerUrl(e.target.value); setStatus(null); setError(""); }}/>{normalized ? <Check className="input-check"/> : <AlertCircle className="input-check"/>}</div><div className="hint">L'adresse sera sauvegardée après un test de connexion réussi.</div>{error && <div className="feedback error"><X/>{error}</div>}{status && <div className="feedback success"><Check/>Connexion confirmée.</div>}<div className="actions"><button className="primary" onClick={checkRuntime} disabled={checking || !normalized}>{checking ? <LoaderCircle className="spin"/> : <Wifi/>}{checking ? "Vérification..." : "Tester et enregistrer"}</button></div></article>
            <article className="panel"><div className="panel-head"><div><label>02 / APPARENCE</label><h2>Préférences</h2><p>Préférences enregistrées localement.</p></div><div className="panel-icon purple"><Monitor/></div></div><label className="field-label" htmlFor="theme">THÈME DE L'APPLICATION</label><select id="theme" className="setting-select" value={theme} onChange={e => saveTheme(e.target.value)}><option value="dark">Sombre</option><option value="light">Clair</option><option value="system">Automatique — suivre Windows</option></select><div className="sysrow"><span>Stockage</span><b>LocalStorage du profil desktop</b></div><div className="sysrow"><span>Télémétrie cloud</span><b className="done-text">Désactivée</b></div><div className="note"><ShieldCheck/>Les réglages d'interface ne quittent pas cet appareil.</div></article>
          </section>
        </>}
        <footer><span>LOCALAI ENGINE　/　OPEN SOURCE PROJECT</span><span>Conçu pour fonctionner hors ligne <ShieldCheck/></span></footer>
      </div>
    </main>
  </div>;
}
