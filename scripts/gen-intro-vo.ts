/**
 * Generates the demo intro voiceover, one take per scene, into
 * remotion-assets/voiceover/demo-intro/<scene>.mp3.
 *
 *   npm run video:voiceover              # missing clips only
 *   npm run video:voiceover -- --force   # all clips
 *   npm run video:voiceover -- how       # one scene (always regenerated)
 *
 * The ElevenLabs key is read at run time only, from the environment or from the
 * file named in ELEVENLABS_ENV_FILE. It is never written anywhere or printed.
 */
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { NARRATION, SCENE_ORDER, VO_FILES, type SceneKey } from "../src/remotion/compositions/demo-intro-script.ts";

// Premade "Sarah": calm, warm, clear. Premade voices work on every plan.
const VOICE_ID = process.env.INTRO_VOICE_ID || "EXAVITQu4vr4xnSDxMaL";

async function keyFromEnv(): Promise<string | undefined> {
  if (process.env.ELEVENLABS_API_KEY) return process.env.ELEVENLABS_API_KEY;
  const file = process.env.ELEVENLABS_ENV_FILE;
  if (!file) return undefined;
  const text = await readFile(file, "utf8").catch(() => "");
  const line = text.split("\n").find((l) => /^\s*ELEVENLABS_API_KEY\s*=/.test(l));
  return line?.split("=").slice(1).join("=").trim().replace(/^["']|["']$/g, "") || undefined;
}

async function main() {
  const apiKey = await keyFromEnv();
  if (!apiKey) {
    console.error("No ElevenLabs key: set ELEVENLABS_API_KEY or ELEVENLABS_ENV_FILE.");
    process.exit(1);
  }
  const args = process.argv.slice(2);
  const force = args.includes("--force");
  const named = args.filter((a) => !a.startsWith("--")) as SceneKey[];
  const scenes = named.length ? SCENE_ORDER.filter((k) => named.includes(k)) : SCENE_ORDER;
  for (const key of scenes) {
    const file = path.join(process.cwd(), "remotion-assets", VO_FILES[key]);
    await mkdir(path.dirname(file), { recursive: true });
    if (!force && !named.length && (await readFile(file).catch(() => null))) {
      console.log(`  ${key}: exists, skip`);
      continue;
    }
    const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}?output_format=mp3_44100_128`, {
      method: "POST",
      headers: { "xi-api-key": apiKey, "content-type": "application/json", accept: "audio/mpeg" },
      body: JSON.stringify({
        text: NARRATION[key],
        model_id: "eleven_multilingual_v2",
        // A little more stability than a marketing read: calm, clinical, confident.
        voice_settings: { stability: 0.55, similarity_boost: 0.8, style: 0.15, use_speaker_boost: true },
      }),
      signal: AbortSignal.timeout(60_000),
    });
    if (!res.ok) {
      console.log(`  ${key}: failed (${res.status})`);
      process.exitCode = 1;
      continue;
    }
    const audio = Buffer.from(await res.arrayBuffer());
    await writeFile(file, audio);
    console.log(`  ${key}: ok (${Math.round(audio.length / 1024)} KB)`);
  }
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
