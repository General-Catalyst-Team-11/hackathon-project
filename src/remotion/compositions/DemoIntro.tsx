/**
 * DemoIntro: ~37-second narrated intro for Team 11's demo (Health Frontier NYC).
 * ENLACE (hospital, discharge, title, dashboard push-in) -> WHY (no UI) -> WHAT (marketplace reveal) -> HOW (cursor-driven compare and approve) -> CLOSE.
 * Visual language follows app/design (PR #20/#44 tokens). All patients are synthetic;
 * facility values are public CMS data (Nov 2026) and labeled synthetic capabilities.
 * Scene timing is driven by the measured voiceover clips (calculateMetadata + Mediabunny).
 */
import type { CSSProperties, ReactNode } from "react";
import {
  AbsoluteFill,
  Html5Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  type CalculateMetadataFunction,
} from "remotion";
import { ALL_FORMATS, Input, UrlSource } from "mediabunny";
import { Cursor } from "./Cursor";
import { SCENE_ORDER, VO_FILES, type SceneKey } from "./demo-intro-script";

export const FPS = 30;
const PAD = 15; // frames of guaranteed silence after each clip
const XFADE = 12;
const VISUAL_MIN: Record<SceneKey, number> = { enlace: 295, why: 210, what: 195, how: 255, close: 150 };
const MUSIC = "music/intro-bed.mp3"; // synthesized with ffmpeg (sine pad), not a sourced track
const MUSIC_LEVEL = 0.08;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------------------------------------------------------------- tokens (app/design)
const T = {
  page: "#F2F2F7",
  surface: "#FFFFFF",
  nested: "#F2F2F7",
  label: "#000000",
  label2: "#636366",
  separator: "rgba(60,60,67,0.29)",
  accent: "#2F5BD3",
  accentTint: "rgba(47,91,211,0.12)",
  ok: "#007A2C",
  okInk: "#006B26",
  okTint: "rgba(0,122,44,0.12)",
  review: "#B04A00",
  reviewInk: "#8F3B00",
  reviewTint: "rgba(176,74,0,0.12)",
  fill: "rgba(120,120,128,0.2)",
  font: "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
};

// ---------------------------------------------------------------- timeline
export type VoSeconds = Record<SceneKey, number>;
export type DemoIntroProps = { voSeconds?: VoSeconds };
export const DEFAULT_VO_SECONDS: VoSeconds = { enlace: 6.64, why: 7.76, what: 5.84, how: 8.96, close: 5.44 };

type Scene = { start: number; dur: number };
export function computeTimeline(vo: VoSeconds) {
  let t = 0;
  const scenes = {} as Record<SceneKey, Scene>;
  for (const k of SCENE_ORDER) {
    const dur = Math.max(Math.ceil(vo[k] * FPS) + PAD, VISUAL_MIN[k]);
    scenes[k] = { start: t, dur };
    t += dur;
  }
  return { scenes, TOTAL: t };
}

async function getAudioDurationSeconds(src: string): Promise<number> {
  const input = new Input({ formats: ALL_FORMATS, source: new UrlSource(src) });
  return input.computeDuration();
}

export const calculateDemoIntroMetadata: CalculateMetadataFunction<DemoIntroProps> = async ({ props }) => {
  const entries = await Promise.all(
    SCENE_ORDER.map(async (k) => [k, await getAudioDurationSeconds(staticFile(VO_FILES[k]))] as const),
  );
  const voSeconds = Object.fromEntries(entries) as VoSeconds;
  return { durationInFrames: computeTimeline(voSeconds).TOTAL, props: { ...props, voSeconds } };
};

// ---------------------------------------------------------------- primitives
function fadeUp(f: number, at: number, len = 12) {
  const o = interpolate(f, [at, at + len], [0, 1], clamp);
  return { opacity: o, transform: `translateY(${(1 - o) * 16}px)` };
}
function pop(f: number, at: number) {
  const s = spring({ frame: f - at, fps: FPS, config: { damping: 200 } });
  return { opacity: s, transform: `scale(${0.96 + 0.04 * s})` };
}

const ICONS: Record<string, ReactNode> = {
  home: <path d="M3 10.5 12 4l9 6.5M5 9.5V20h14V9.5M9.5 20v-6h5v6" />,
  building: <path d="M4 20V8l8-4 8 4v12M9 20v-5h6v5" />,
  sparkle: <path d="M12 3.5c.6 4.2 2.3 6 6.5 6.5-4.2.6-5.9 2.3-6.5 6.5-.6-4.2-2.3-5.9-6.5-6.5 4.2-.5 5.9-2.3 6.5-6.5z" />,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
  alert: <><path d="M12 3.8 21.3 19.5H2.7z" /><path d="M12 10v4.2M12 17v.1" /></>,
  doc: <><path d="M7 3.5h7l4 4v13H7z" /><path d="M14 3.5v4h4M9.5 12h6M9.5 15.5h6" /></>,
  person: <><circle cx="12" cy="8.5" r="3.5" /><path d="M5 20c.8-3.8 3.6-5.5 7-5.5s6.2 1.7 7 5.5" /></>,
  chat: <path d="M4.5 5.5h15v10h-8l-4 3.5v-3.5h-3z" />,
};
function Icon({ name, size = 24, color = "currentColor" }: { name: keyof typeof ICONS; size?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" style={{ flex: "none" }}>
      {ICONS[name]}
    </svg>
  );
}

type Tone = "ok" | "review" | "suggested" | "neutral";
function Pill({ tone = "neutral", children, size = 18 }: { tone?: Tone; children: ReactNode; size?: number }) {
  const map: Record<Tone, [string, string]> = {
    ok: [T.okTint, T.okInk],
    review: [T.reviewTint, T.reviewInk],
    suggested: [T.accentTint, T.accent],
    neutral: [T.fill, T.label],
  };
  const [bg, fg] = map[tone];
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 8, background: bg, color: fg, fontWeight: 600, fontSize: size, lineHeight: 1.2, padding: "6px 14px", borderRadius: 999, whiteSpace: "nowrap" }}>
      {children}
    </span>
  );
}

const card: CSSProperties = { background: T.surface, borderRadius: 24, boxShadow: "0 1px 2px rgba(0,0,0,0.06), 0 10px 30px rgba(0,0,0,0.05)" };

function Chrome() {
  return (
    <>
      <div style={{ position: "absolute", left: 80, top: 56, display: "flex", alignItems: "center", gap: 12, fontSize: 24, fontWeight: 600 }}>
        <Img src={staticFile(LOGO)} style={{ height: 44 }} />
        <span style={{ color: T.label2 }}>Placement marketplace</span>
      </div>
      <div style={{ position: "absolute", right: 80, top: 62, fontSize: 18, fontWeight: 600, color: T.label2, border: "1.5px solid #86868B", borderRadius: 999, padding: "4px 14px" }}>Synthetic data</div>
    </>
  );
}

function Star({ filled }: { filled: boolean }) {
  return (
    <svg width={34} height={34} viewBox="0 0 24 24" fill={filled ? "#1F2937" : "none"} stroke="#1F2937" strokeWidth={1.6} strokeLinejoin="round">
      <path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9l-5.2 2.8 1-5.9L3.5 9.7l5.9-.8z" />
    </svg>
  );
}

// ---------------------------------------------------------------- scenes
const LOGO = "brand/enlace-logo.png"; // app/portal/enlace-logo.png, 890x320, white background

/**
 * Opening footage. Both shots are flat SVG illustrations until generated footage exists:
 * set a path under remotion-assets/ (image or mp4) and it replaces the illustration.
 */
// Runway gen4_image stills animated with gen4_turbo (scripts/gen-runway-assets.ts). Set to null for the illustrations.
export const ENTRY_MEDIA: { hospital: string | null; discharge: string | null } = { hospital: "footage/hospital.mp4", discharge: "footage/discharge.mp4" };

function Media({ src, f }: { src: string; f: number }) {
  const style: CSSProperties = { width: "100%", height: "100%", objectFit: "cover" };
  return /\.(mp4|webm|mov)$/i.test(src)
    ? <OffthreadVideo src={staticFile(src)} muted style={style} />
    : <Img src={staticFile(src)} style={{ ...style, transform: `scale(${1 + f * 0.0006})` }} />;
}

function HospitalArt() {
  const win = [] as ReactNode[];
  for (let r = 0; r < 5; r += 1) for (let c = 0; c < 12; c += 1) {
    win.push(<rect key={`${r}-${c}`} x={520 + c * 76} y={300 + r * 74} width={44} height={44} rx={6} fill={(r * 7 + c * 3) % 5 === 0 ? "#FDE9B8" : "#BFD3F2"} />);
  }
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#CFE0F7" /><stop offset="1" stopColor="#F2F2F7" /></linearGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#sky)" />
      <rect x={460} y={220} width={1000} height={640} rx={10} fill="#FFFFFF" />
      <rect x={460} y={220} width={1000} height={40} fill="#E5E5EA" />
      {win}
      <rect x={210} y={480} width={300} height={380} rx={8} fill="#F7F7FA" />
      <rect x={1410} y={420} width={330} height={440} rx={8} fill="#F7F7FA" />
      {[0, 1, 2].map((r) => [0, 1, 2].map((c) => <rect key={`l${r}${c}`} x={240 + c * 90} y={520 + r * 90} width={54} height={54} rx={6} fill="#BFD3F2" />))}
      {[0, 1, 2, 3].map((r) => [0, 1, 2].map((c) => <rect key={`r${r}${c}`} x={1445 + c * 100} y={460 + r * 90} width={60} height={54} rx={6} fill="#BFD3F2" />))}
      <rect x={760} y={690} width={400} height={170} fill="#9DB7E3" />
      <rect x={720} y={660} width={480} height={34} rx={8} fill={T.accent} />
      <text x={960} y={684} textAnchor="middle" fontSize={22} fontWeight={700} fill="#fff" fontFamily={T.font} letterSpacing={3}>NORTHSIDE HOSPITAL</text>
      <rect x={0} y={860} width={1920} height={220} fill="#E3E8EF" />
      <rect x={0} y={860} width={1920} height={10} fill="#D1D7E0" />
      {[150, 1800].map((x) => <g key={x}><rect x={x - 8} y={760} width={16} height={100} fill="#8A7A66" /><circle cx={x} cy={730} r={70} fill="#7FB58A" /></g>)}
    </svg>
  );
}

function Figure({ x, y, shirt, h = 1 }: { x: number; y: number; shirt: string; h?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${h})`}>
      <circle cx={0} cy={-250} r={34} fill="#C68B6E" />
      <rect x={-46} y={-210} width={92} height={150} rx={40} fill={shirt} />
      <rect x={-38} y={-80} width={32} height={150} rx={14} fill="#3A3F4B" />
      <rect x={6} y={-80} width={32} height={150} rx={14} fill="#3A3F4B" />
    </g>
  );
}

function DischargeArt({ f }: { f: number }) {
  const roll = interpolate(f, [0, 90], [0, 140], clamp);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <rect width={1920} height={1080} fill="#F2F2F7" />
      <rect x={0} y={0} width={1920} height={760} fill="#FFFFFF" />
      <rect x={520} y={140} width={880} height={620} fill="#DCE6F6" />
      <rect x={520} y={140} width={440} height={620} fill="#E8EFFA" stroke="#C9D6EE" strokeWidth={6} />
      <rect x={960} y={140} width={440} height={620} fill="#E8EFFA" stroke="#C9D6EE" strokeWidth={6} />
      <rect x={470} y={90} width={980} height={56} rx={10} fill={T.accent} />
      <text x={960} y={128} textAnchor="middle" fontSize={28} fontWeight={700} fill="#fff" fontFamily={T.font} letterSpacing={4}>MAIN ENTRANCE</text>
      <rect x={0} y={760} width={1920} height={320} fill="#E3E8EF" />
      <g transform={`translate(${roll} 0)`}>
        {/* caregiver pushing */}
        <Figure x={700} y={790} shirt="#2E8B7A" h={1.25} />
        {/* wheelchair and patient */}
        <g>
          <circle cx={930} cy={900} r={86} fill="none" stroke="#4B5563" strokeWidth={14} />
          <circle cx={1040} cy={950} r={30} fill="none" stroke="#4B5563" strokeWidth={10} />
          <path d="M790 690 L830 690 L860 860 L1060 860" fill="none" stroke="#4B5563" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" />
          <rect x={850} y={760} width={190} height={30} rx={10} fill="#6B7280" />
          <circle cx={900} cy={560} r={36} fill="#B9826A" />
          <path d="M860 560 q40 -60 80 0" fill="#D9D9DE" />
          <rect x={855} y={600} width={100} height={170} rx={42} fill="#9B87C4" />
          <rect x={900} y={740} width={150} height={44} rx={20} fill="#3A3F4B" />
          <rect x={1020} y={740} width={36} height={150} rx={16} fill="#3A3F4B" />
          <rect x={804} y={640} width={20} height={60} rx={8} fill="#4B5563" />
        </g>
      </g>
      {/* nurse */}
      <Figure x={1420} y={790} shirt={T.accent} h={1.25} />
      <rect x={1335} y={560} width={60} height={80} rx={6} fill="#FFFFFF" stroke="#C9D6EE" strokeWidth={4} />
    </svg>
  );
}

const DASH_PATIENTS: [string, string, Tone][] = [
  ["Elena Ruiz (synthetic) · 74 · hip fracture", "Awaiting SNF placement · 3 offers", "review"],
  ["Frank Kowalski (synthetic)", "Tasks pending from SNF nurse", "review"],
  ["Dolores Reyes (synthetic)", "Needs new discharge", "neutral"],
  ["Irina Sokolova (synthetic)", "Awaiting SNF placement · 1 offer", "review"],
  ["Walter Brandt (synthetic)", "Placed in SNF", "ok"],
];
const DASH_ROW = { x: 120, y: 470, w: 1680, h: 92 };

function Dashboard({ f }: { f: number }) {
  const stats: [string, string][] = [["1", "Needs new discharge"], ["1", "Tasks pending from SNF nurse"], ["2", "Awaiting SNF placement"], ["1", "Placed in SNF"]];
  const focus = interpolate(f, [26, 40], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: T.page, fontFamily: T.font, color: T.label }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 110, background: "rgba(255,255,255,0.92)", borderBottom: `1px solid ${T.separator}`, display: "flex", alignItems: "center", gap: 22, padding: "0 80px" }}>
        <Img src={staticFile(LOGO)} style={{ height: 56 }} />
        <span style={{ fontSize: 26, fontWeight: 600, color: T.label2 }}>Placement marketplace</span>
        <span style={{ marginLeft: "auto", fontSize: 18, fontWeight: 600, color: T.label2, border: "1.5px solid #86868B", borderRadius: 999, padding: "4px 14px" }}>Synthetic data</span>
      </div>
      <div style={{ position: "absolute", left: 120, top: 160, fontSize: 44, fontWeight: 700, letterSpacing: -0.4 }}>Northside Hospital (synthetic) · discharges</div>
      <div style={{ position: "absolute", left: 120, top: 250, width: 1680, display: "flex", gap: 20 }}>
        {stats.map(([n, l]) => (
          <div key={l} style={{ ...card, flex: 1, padding: "22px 26px" }}>
            <div style={{ fontSize: 44, fontWeight: 700 }}>{n}</div>
            <div style={{ fontSize: 19, color: T.label2 }}>{l}</div>
          </div>
        ))}
      </div>
      <div style={{ ...card, position: "absolute", left: DASH_ROW.x, top: DASH_ROW.y - 64, width: DASH_ROW.w, height: 64 + DASH_PATIENTS.length * DASH_ROW.h, overflow: "hidden" }}>
        <div style={{ height: 64, display: "flex", alignItems: "center", padding: "0 30px", fontSize: 18, fontWeight: 600, color: T.label2, letterSpacing: 0.5 }}>PATIENTS READY FOR PLACEMENT</div>
        {DASH_PATIENTS.map(([name, status, tone], i) => (
          <div key={name} style={{ height: DASH_ROW.h, borderTop: `1px solid ${T.separator}`, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 30px", fontSize: 25,
            background: i === 0 ? `rgba(47,91,211,${0.1 * focus})` : undefined, boxShadow: i === 0 ? `inset 4px 0 0 rgba(47,91,211,${focus})` : undefined, opacity: i === 0 ? 1 : 1 - 0.45 * focus }}>
            <span style={{ display: "flex", alignItems: "center", gap: 14, fontWeight: i === 0 ? 700 : 500 }}><Icon name="person" color={T.label2} />{name}</span>
            <Pill tone={tone}>{status}</Pill>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
}

// Entry timing (scene frames). LOGO_AT matches "This is Enlace" in the clip (~5.2 s).
const DISCHARGE_AT = 60;
const LOGO_AT = 152;
const DASH_AT = 205;

function Entry({ f }: { f: number }) {
  const hosp = interpolate(f, [0, DISCHARGE_AT + 14], [1, 1.08], clamp);
  const dischargeO = interpolate(f, [DISCHARGE_AT, DISCHARGE_AT + 14], [0, 1], clamp);
  const logoO = interpolate(f, [LOGO_AT - 6, LOGO_AT + 8, DASH_AT, DASH_AT + 10], [0, 1, 1, 0], clamp);
  const dim = interpolate(f, [LOGO_AT - 6, LOGO_AT + 8], [0, 0.55], clamp);
  const dashO = interpolate(f, [DASH_AT, DASH_AT + 14], [0, 1], clamp);
  // Push in on Elena's row: start wide, settle on the highlighted row.
  const push = spring({ frame: f - DASH_AT - 20, fps: FPS, config: { damping: 200 }, durationInFrames: 60 });
  const scale = interpolate(dashO, [0, 1], [0.94, 1]) * (1 + 0.18 * push);
  const originY = DASH_ROW.y + DASH_ROW.h / 2;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${hosp})` }}>
        {ENTRY_MEDIA.hospital ? <Media src={ENTRY_MEDIA.hospital} f={f} /> : <HospitalArt />}
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: dischargeO }}>
        <Sequence from={DISCHARGE_AT} layout="none">
          {ENTRY_MEDIA.discharge ? <Media src={ENTRY_MEDIA.discharge} f={f - DISCHARGE_AT} /> : <DischargeArt f={f - DISCHARGE_AT} />}
        </Sequence>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 80, bottom: 70, display: "flex", gap: 12, ...fadeUp(f, 8) }}>
        <Pill size={22}>{f < DISCHARGE_AT + 7 ? "Northside Hospital (synthetic)" : "Discharge day · Elena Ruiz (synthetic), 74"}</Pill>
      </div>
      <AbsoluteFill style={{ background: `rgba(242,242,247,${dim})` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: logoO }}>
        <div style={{ ...card, padding: "36px 56px", display: "flex", flexDirection: "column", alignItems: "center", gap: 18, transform: `scale(${0.96 + 0.04 * Math.min(1, logoO * 1.2)})` }}>
          <Img src={staticFile(LOGO)} style={{ width: 620 }} />
          <div style={{ fontSize: 26, color: T.label2, fontWeight: 600 }}>Team 11 · Health Frontier NYC</div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: dashO, transform: `scale(${scale})`, transformOrigin: `960px ${originY}px` }}>
        <Dashboard f={f - DASH_AT} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

function Why({ f }: { f: number }) {
  return (
    <AbsoluteFill>
      <Chrome />
      <div style={{ ...card, position: "absolute", left: 160, top: 250, width: 700, padding: 44, display: "flex", flexDirection: "column", gap: 22, ...pop(f, 4) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, color: T.label2, fontSize: 22 }}><Icon name="building" /> Skilled nursing facility · Maspeth, Queens</div>
        <div style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.15 }}>Central Queens Rehab &amp; Nursing</div>
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div style={{ display: "flex", gap: 2 }}>{[1, 2, 3, 4, 5].map((i) => <Star key={i} filled={i <= 3} />)}</div>
          <span style={{ fontSize: 24, color: T.label2 }}>3 stars overall</span>
          <Pill tone="ok">3 beds open</Pill>
        </div>
        <div style={{ height: 1, background: T.separator, ...fadeUp(f, 60) }} />
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, ...fadeUp(f, 66) }}>
          <span style={{ fontSize: 24 }}>Adjusted RN hours per resident day</span>
          <Pill tone="review"><Icon name="alert" size={18} />0.36 · bottom quarter</Pill>
        </div>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16, ...fadeUp(f, 80) }}>
          <span style={{ fontSize: 24 }}>Discharge to community</span>
          <Pill tone="review"><Icon name="alert" size={18} />30.9% · worse than national</Pill>
        </div>
        <div style={{ fontSize: 18, color: T.label2, ...fadeUp(f, 90) }}>CMS provider data, Nov 2026</div>
      </div>
      <div style={{ position: "absolute", left: 980, top: 330, width: 780, display: "flex", flexDirection: "column", gap: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 24, color: T.label2, ...fadeUp(f, 20) }}>
          <Icon name="person" /> Elena Ruiz (synthetic), 74 · hip fracture · daughter prefers Spanish
        </div>
        <div style={{ fontSize: 64, fontWeight: 700, lineHeight: 1.12, letterSpacing: -0.5, ...fadeUp(f, 118, 16) }}>
          Can this team safely take over this patient's care?
        </div>
      </div>
    </AbsoluteFill>
  );
}

const HOSP = { x: 200, y: 430, w: 460, h: 220 };
const SNFS = [
  { name: "Queens Boulevard Extended Care", sub: "Woodside · Spanish-speaking staff", offer: "Offer · plan as written", tone: "suggested" as Tone, at: 92 },
  { name: "Central Queens Rehab & Nursing", sub: "Maspeth · 2 fit flags", offer: "Offer · add an interpreter", tone: "suggested" as Tone, at: 106 },
  { name: "New York Center for Rehab", sub: "Astoria", offer: "No open bed reported", tone: "neutral" as Tone, at: 120 },
];
const SNF_X = 1180;
const SNF_W = 560;
const SNF_H = 170;
const snfY = (i: number) => 230 + i * 225;

function What({ f }: { f: number }) {
  return (
    <AbsoluteFill>
      <Chrome />
      <div style={{ position: "absolute", left: 160, top: 150, fontSize: 52, fontWeight: 700, letterSpacing: -0.5, ...fadeUp(f, 0) }}>Send once. Facilities answer.</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {SNFS.map((_, i) => {
          const x1 = HOSP.x + HOSP.w, y1 = HOSP.y + HOSP.h / 2, x2 = SNF_X, y2 = snfY(i) + SNF_H / 2;
          const len = Math.hypot(x2 - x1, y2 - y1) + 80;
          const draw = interpolate(f, [24 + i * 10, 52 + i * 10], [len, 0], clamp);
          return (
            <path key={i} d={`M${x1} ${y1} C ${x1 + 220} ${y1}, ${x2 - 220} ${y2}, ${x2} ${y2}`} fill="none" stroke={T.accent} strokeWidth={3}
              strokeDasharray={len} strokeDashoffset={draw} opacity={0.55} />
          );
        })}
      </svg>
      <div style={{ ...card, position: "absolute", left: HOSP.x, top: HOSP.y, width: HOSP.w, height: HOSP.h, padding: 34, display: "flex", flexDirection: "column", gap: 14, ...pop(f, 6) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 22, color: T.label2 }}><Icon name="home" /> Northside Hospital (synthetic)</div>
        <div style={{ fontSize: 34, fontWeight: 700 }}>Referral · E.R., 74</div>
        <div style={{ display: "flex", gap: 10 }}><Pill tone="review">Tier 1</Pill><Pill>Hip fracture</Pill></div>
      </div>
      {SNFS.map((s, i) => (
        <div key={s.name} style={{ ...card, position: "absolute", left: SNF_X, top: snfY(i), width: SNF_W, height: SNF_H, padding: 28, display: "flex", flexDirection: "column", gap: 10, ...pop(f, 34 + i * 10) }}>
          <div style={{ fontSize: 28, fontWeight: 700 }}>{s.name}</div>
          <div style={{ fontSize: 20, color: T.label2 }}>{s.sub}</div>
          <div style={{ ...fadeUp(f, s.at) }}><Pill tone={s.tone}>{s.offer}</Pill></div>
        </div>
      ))}
    </AbsoluteFill>
  );
}

// HOW layout (fixed so the cursor can target the button exactly)
const TBL = { x: 120, y: 210, w: 1120, label: 330, col: 395, head: 112, row: 76 };
const ROWS: [string, ReactNode, ReactNode][] = [
  ["Fit for a Tier 1 patient", <Pill tone="ok" key="a"><Icon name="check" size={18} />Strong fit</Pill>, <Pill tone="review" key="b"><Icon name="alert" size={18} />2 flags</Pill>],
  ["RN hours per day, adjusted (CMS)", "0.75", "0.36 · bottom quarter"],
  ["Discharge to community (CMS)", "62.4% · better than national", "30.9% · worse than national"],
  ["Staff languages (synthetic)", "English, Spanish, Tagalog", "English · phone interpreter"],
  ["Plan changes proposed", "None", "Add an interpreter"],
];
const ACTIONS_Y = TBL.y + TBL.head + ROWS.length * TBL.row;
const APPROVE = { x: TBL.x + TBL.label + 26, y: ACTIONS_Y + 28, w: 250, h: 58 };
// Aim at the right end of the button so the tooltip sits beside the label, not on it.
export const APPROVE_CENTER = { x: APPROVE.x + APPROVE.w - 34, y: APPROVE.y + APPROVE.h / 2 };
const CLICK = 186; // on "The nurse approves" (~6.0 s into the clip)

function How({ f }: { f: number }) {
  const approved = f >= CLICK + 2;
  const after = interpolate(f, [CLICK + 2, CLICK + 12], [0, 1], clamp);
  const colX = (c: number) => TBL.x + TBL.label + c * TBL.col;
  return (
    <AbsoluteFill>
      <Chrome />
      <div style={{ position: "absolute", left: TBL.x, top: 140, fontSize: 24, color: T.label2, ...fadeUp(f, 0) }}>Compare offers · Elena Ruiz (synthetic)</div>
      <div style={{ ...card, position: "absolute", left: TBL.x, top: TBL.y, width: TBL.w, height: TBL.head + ROWS.length * TBL.row + 114, overflow: "hidden", ...pop(f, 2) }}>
        <div style={{ position: "absolute", left: TBL.label, top: 0, width: TBL.col, bottom: 0, background: T.accentTint }} />
        <div style={{ position: "absolute", left: TBL.label + TBL.col, top: 0, width: TBL.col, bottom: 0, background: "#fff", opacity: approved ? 0.55 * after : 0 }} />
        {["Queens Boulevard Extended Care", "Central Queens Rehab & Nursing"].map((n, c) => (
          <div key={n} style={{ position: "absolute", left: TBL.label + c * TBL.col + 26, top: 28, width: TBL.col - 40, fontSize: 25, fontWeight: 700, lineHeight: 1.2, opacity: c === 1 ? 1 - 0.5 * after : 1 }}>{n}</div>
        ))}
        {ROWS.map(([label, a, b], r) => {
          const y = TBL.head + r * TBL.row;
          return (
            <div key={label} style={{ position: "absolute", left: 0, top: y, width: TBL.w, height: TBL.row, borderTop: `1px solid ${T.separator}`, ...fadeUp(f, 8 + r * 6, 10) }}>
              <div style={{ position: "absolute", left: 26, top: 0, height: TBL.row, display: "flex", alignItems: "center", fontSize: 21, color: T.label2, width: TBL.label - 40 }}>{label}</div>
              {[a, b].map((v, c) => (
                <div key={c} style={{ position: "absolute", left: TBL.label + c * TBL.col + 26, top: 0, height: TBL.row, display: "flex", alignItems: "center", fontSize: 22, opacity: c === 1 ? 1 - 0.5 * after : 1,
                  boxShadow: c === 1 && r > 0 && r < 3 ? `inset 0 0 0 ${interpolate(f, [86 + r * 8, 96 + r * 8, 120 + r * 8], [0, 3, 0], clamp)}px ${T.review}` : undefined, borderRadius: 10, paddingRight: 10 }}>{v}</div>
              ))}
            </div>
          );
        })}
        <div style={{ position: "absolute", left: 0, top: ACTIONS_Y - TBL.y, width: TBL.w, height: 114, borderTop: `1px solid ${T.separator}` }} />
      </div>
      {/* actions */}
      <div style={{ position: "absolute", left: APPROVE.x, top: APPROVE.y, width: APPROVE.w, height: APPROVE.h, borderRadius: 14, display: "flex", alignItems: "center", justifyContent: "center", gap: 10, fontSize: 22, fontWeight: 600,
        background: approved ? T.okTint : T.accent, color: approved ? T.okInk : "#fff", ...fadeUp(f, 30) }}>
        <Icon name={approved ? "check" : "doc"} size={22} />{approved ? "Plan approved" : "Approve this plan"}
      </div>
      <div style={{ position: "absolute", left: colX(1) + 26, top: APPROVE.y, height: APPROVE.h, display: "flex", alignItems: "center", ...fadeUp(f, 30) }}>
        {approved ? <Pill>Placed elsewhere</Pill> : <span style={{ background: T.fill, borderRadius: 14, padding: "14px 24px", fontSize: 22, fontWeight: 600 }}>Decline</span>}
      </div>

      {/* agent rail */}
      <div style={{ ...card, position: "absolute", left: 1300, top: TBL.y, width: 500, padding: 32, display: "flex", flexDirection: "column", gap: 20, ...pop(f, 20) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 26, fontWeight: 700 }}>
          <span style={{ display: "grid", placeItems: "center", width: 40, height: 40, borderRadius: 11, background: T.accent, color: "#fff" }}><Icon name="sparkle" size={24} /></span>Placement agent
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", ...fadeUp(f, 34) }}><Pill size={16}>Hospital</Pill><Pill size={16}>Patient</Pill><Pill size={16}>3 facilities</Pill></div>
        <div style={{ background: T.accentTint, borderRadius: 16, padding: 20, fontSize: 21, lineHeight: 1.35, ...fadeUp(f, 52) }}>
          <b>Suggest Queens Boulevard.</b> Meets the Tier 1 rules, speaks Lucia's language, and needs no plan change.
        </div>
        <div style={{ fontSize: 17, color: T.label2, ...fadeUp(f, 64) }}>Sources: CMS provider data, Nov 2026 · facility profile (synthetic)</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 10, ...fadeUp(f, 96) }}>
          <div style={{ fontSize: 16, fontWeight: 600, color: T.label2, letterSpacing: 0.5 }}>NEXT BEST ACTIONS</div>
          <div style={{ background: T.nested, borderRadius: 12, padding: "14px 16px", fontSize: 20 }}>Contact New York Center: capacity not reported</div>
          <div style={{ background: T.nested, borderRadius: 12, padding: "14px 16px", fontSize: 20 }}>Ask whether atorvastatin should restart</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: TBL.x, top: ACTIONS_Y + 150, display: "flex", alignItems: "center", gap: 12, fontSize: 24, fontWeight: 600, color: T.okInk, opacity: interpolate(f, [CLICK + 14, CLICK + 26], [0, 1], clamp) }}>
        <Icon name="check" size={26} color={T.ok} /> Placement recorded only after the nurse approves the plan
      </div>
      <Cursor
        points={[
          { frame: 142, x: 1560, y: 940 },
          { frame: 170, x: APPROVE_CENTER.x, y: APPROVE_CENTER.y },
          { frame: 254, x: APPROVE_CENTER.x, y: APPROVE_CENTER.y },
          { frame: 274, x: APPROVE_CENTER.x + 260, y: APPROVE_CENTER.y + 120 },
        ]}
        clicks={[{ frame: CLICK, label: "Approve" }]}
        visibleFrom={142}
        visibleTo={279}
      />
    </AbsoluteFill>
  );
}

function Close({ f }: { f: number }) {
  const lines: [keyof typeof ICONS, string][] = [["check", "Safer placement"], ["doc", "An agreed care plan"], ["chat", "A family that hears what changed"]];
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 36 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, ...pop(f, 2) }}>
          <Img src={staticFile(LOGO)} style={{ width: 520 }} />
        </div>
        <div style={{ display: "flex", gap: 22 }}>
          {lines.map(([icon, text], i) => (
            <div key={text} style={{ ...card, display: "flex", alignItems: "center", gap: 14, padding: "20px 28px", fontSize: 28, fontWeight: 600, ...fadeUp(f, 10 + i * 22) }}>
              <Icon name={icon} size={28} color={T.accent} />{text}
            </div>
          ))}
        </div>
        <div style={{ fontSize: 24, color: T.label2, ...fadeUp(f, 80) }}>Team 11 · Health Frontier NYC · synthetic patients, simulated placement</div>
      </div>
    </AbsoluteFill>
  );
}

const SCENES: Record<SceneKey, (p: { f: number }) => ReactNode> = { enlace: Entry, why: Why, what: What, how: How, close: Close };

function SceneShell({ k, lead, dur, last }: { k: SceneKey; lead: number; dur: number; last: boolean }) {
  const frame = useCurrentFrame();
  const f = frame - lead;
  const inO = lead ? interpolate(frame, [0, lead], [0, 1], clamp) : 1;
  const outO = last ? interpolate(f, [dur - 14, dur], [1, 0], clamp) : 1;
  const Scene = SCENES[k];
  return (
    <AbsoluteFill style={{ background: T.page, opacity: inO * outO, fontFamily: T.font, color: T.label }}>
      <Scene f={f} />
    </AbsoluteFill>
  );
}

export function DemoIntro({ voSeconds }: DemoIntroProps) {
  const { scenes, TOTAL } = computeTimeline(voSeconds ?? DEFAULT_VO_SECONDS);
  return (
    <AbsoluteFill style={{ background: T.page }}>
      {SCENE_ORDER.map((k, i) => {
        const { start, dur } = scenes[k];
        const lead = i === 0 ? 0 : XFADE;
        return (
          <Sequence key={k} from={start - lead} durationInFrames={dur + lead} name={k}>
            <SceneShell k={k} lead={lead} dur={dur} last={i === SCENE_ORDER.length - 1} />
          </Sequence>
        );
      })}
      {SCENE_ORDER.map((k) => {
        const { start, dur } = scenes[k];
        return (
          <Sequence key={`vo-${k}`} from={start} durationInFrames={dur} name={`vo ${k}`}>
            <Html5Audio src={staticFile(VO_FILES[k])} volume={(fr) => interpolate(fr, [0, 4, dur - 10, dur], [0, 1, 1, 0], clamp)} />
          </Sequence>
        );
      })}
      <Html5Audio src={staticFile(MUSIC)} volume={(fr) => interpolate(fr, [0, 30, TOTAL - 45, TOTAL], [0, MUSIC_LEVEL, MUSIC_LEVEL, 0], clamp)} />
    </AbsoluteFill>
  );
}
