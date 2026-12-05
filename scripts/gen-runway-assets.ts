/**
 * Generates the demo intro's Runway assets (uses paid project credits):
 *   footage: hospital + discharge stills (gen4_image) animated to 5 s clips (gen4_turbo)
 *   voice:   every narration line re-voiced with a Runway preset (eleven_v3)
 *
 *   npm run video:runway -- footage
 *   npm run video:runway -- voice [scene...]
 *
 * The key is read at run time only, from RUNWAYML_API_SECRET or the file named in
 * RUNWAY_ENV_FILE. It is never written anywhere or printed. All people shown are
 * generated (synthetic); prompts ask for no readable text or logos.
 */
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { NARRATION, SCENE_ORDER, VO_FILES, type SceneKey } from "../src/remotion/compositions/demo-intro-script.ts";

const BASE = "https://api.dev.runwayml.com";
const VOICE = process.env.INTRO_RUNWAY_VOICE || "Serene";
const OUT = path.join(process.cwd(), "remotion-assets");

const SHOTS = {
  hospital: {
    image:
      "Wide establishing shot of a modern mid-rise city hospital exterior in soft morning light, glass main entrance with a covered drop-off, a few street trees, clean and calm, photorealistic, no readable text, no logos, no signage lettering",
    motion: "Slow steady push-in toward the hospital entrance, leaves moving gently, calm",
  },
  discharge: {
    image:
      "At a hospital's glass main entrance, an older Latina woman in her seventies sits in a wheelchair with a light blanket on her lap, a nurse in navy scrubs pushes the wheelchair outside, her adult daughter walks beside her holding a bag, warm daylight, photorealistic documentary style, medium-wide shot, no readable text, no logos",
    motion: "The nurse slowly pushes the wheelchair forward out of the doors while the daughter walks alongside, steady camera, natural movement",
  },
} as const;

async function apiKey(): Promise<string> {
  if (process.env.RUNWAYML_API_SECRET) return process.env.RUNWAYML_API_SECRET;
  const file = process.env.RUNWAY_ENV_FILE;
  const text = file ? await readFile(file, "utf8").catch(() => "") : "";
  const line = text.split("\n").find((l) => /^\s*RUNWAYML_API_SECRET\s*=/.test(l));
  const key = line?.split("=").slice(1).join("=").trim().replace(/^["']|["']$/g, "");
  if (!key) throw new Error("No Runway key: set RUNWAYML_API_SECRET or RUNWAY_ENV_FILE.");
  return key;
}

async function call(key: string, method: string, route: string, body?: unknown) {
  const res = await fetch(`${BASE}${route}`, {
    method,
    headers: { Authorization: `Bearer ${key}`, "X-Runway-Version": "2024-11-06", "content-type": "application/json", "X-Runway-Tags": "demo-intro" },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(60_000),
  });
  const json = (await res.json().catch(() => ({}))) as Record<string, unknown>;
  if (!res.ok) throw new Error(`${route} failed (${res.status}): ${JSON.stringify(json).slice(0, 400)}`);
  return json;
}

/** Create a task and poll every 6 s (docs: no faster than 5 s), at most 10 minutes. */
async function run(key: string, route: string, body: unknown, label: string): Promise<string> {
  const { id } = (await call(key, "POST", route, body)) as { id: string };
  console.log(`  ${label}: task ${id}`);
  for (let i = 0; i < 100; i += 1) {
    await new Promise((r) => setTimeout(r, 6000));
    const t = (await call(key, "GET", `/v1/tasks/${id}`)) as { status: string; output?: string[]; failure?: string; failureCode?: string; cost?: { credits?: number } };
    if (t.status === "SUCCEEDED" && t.output?.[0]) {
      console.log(`  ${label}: done${t.cost?.credits != null ? ` (${t.cost.credits} credits)` : ""}`);
      return t.output[0];
    }
    if (t.status === "FAILED" || t.status === "CANCELLED") throw new Error(`${label} ${t.status}: ${t.failureCode ?? ""} ${t.failure ?? ""} (task ${id})`);
  }
  throw new Error(`${label} timed out (task ${id})`);
}

async function download(url: string, file: string) {
  const res = await fetch(url, { signal: AbortSignal.timeout(120_000) });
  if (!res.ok) throw new Error(`download failed (${res.status}) for ${path.basename(file)}`);
  await mkdir(path.dirname(file), { recursive: true });
  await writeFile(file, Buffer.from(await res.arrayBuffer()));
}

async function footage(key: string) {
  for (const [name, shot] of Object.entries(SHOTS)) {
    const still = await run(key, "/v1/text_to_image", { model: "gen4_image", promptText: shot.image, ratio: "1920:1080" }, `${name} still`);
    await download(still, path.join(OUT, "footage", `${name}.png`));
    const clip = await run(key, "/v1/image_to_video", { model: "gen4_turbo", promptImage: still, promptText: shot.motion, ratio: "1280:720", duration: 5 }, `${name} clip`);
    await download(clip, path.join(OUT, "footage", `${name}.mp4`));
  }
}

async function voice(key: string, named: string[]) {
  const scenes = named.length ? SCENE_ORDER.filter((k) => named.includes(k)) : SCENE_ORDER;
  for (const k of scenes as readonly SceneKey[]) {
    const url = await run(key, "/v1/text_to_speech", {
      model: "eleven_v3",
      promptText: NARRATION[k],
      voice: { type: "runway-preset", presetId: VOICE },
      stability: 0.55,
      languageCode: "en",
    }, `voice ${k}`);
    await download(url, path.join(OUT, VO_FILES[k]));
  }
}

async function main() {
  const [mode, ...rest] = process.argv.slice(2);
  const key = await apiKey();
  if (mode === "footage") await footage(key);
  else if (mode === "voice") await voice(key, rest);
  else throw new Error("Usage: video:runway -- footage | voice [scene...]");
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
