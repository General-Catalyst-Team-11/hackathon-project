import { Easing, interpolate, useCurrentFrame } from "remotion";

/**
 * macOS-style pointer for cursor-driven demos. A pure function of the frame:
 * glides between waypoints, pulses on each click, and shows a verb tooltip
 * just before the click. Points are the tip position in composition pixels.
 */
export type CursorPoint = { frame: number; x: number; y: number };
export type CursorClick = { frame: number; label: string };

const EASE = Easing.bezier(0.4, 0, 0.2, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

function positionAt(frame: number, points: CursorPoint[]): { x: number; y: number } {
  if (points.length === 0) return { x: 0, y: 0 };
  if (frame <= points[0].frame) return points[0];
  for (let i = 1; i < points.length; i += 1) {
    const a = points[i - 1];
    const b = points[i];
    if (frame <= b.frame) {
      const t = interpolate(frame, [a.frame, b.frame], [0, 1], { ...clamp, easing: EASE });
      return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
    }
  }
  return points[points.length - 1];
}

export function Cursor({ points, clicks = [], fps = 30, visibleFrom = 0, visibleTo = Infinity }: {
  points: CursorPoint[];
  clicks?: CursorClick[];
  fps?: number;
  visibleFrom?: number;
  visibleTo?: number;
}) {
  const frame = useCurrentFrame();
  if (frame < visibleFrom || frame > visibleTo) return null;
  const { x, y } = positionAt(frame, points);
  const fadeIn = interpolate(frame, [visibleFrom, visibleFrom + 6], [0, 1], clamp);
  const fadeOut = Number.isFinite(visibleTo) ? interpolate(frame, [visibleTo - 6, visibleTo], [1, 0], clamp) : 1;

  // Click pulse: 1.0 -> 0.85 -> 1.0 over 6 frames.
  let scale = 1;
  for (const c of clicks) {
    if (frame >= c.frame && frame <= c.frame + 6) scale = interpolate(frame, [c.frame, c.frame + 3, c.frame + 6], [1, 0.85, 1], clamp);
  }

  // Tooltip: in ~200ms before the click, out ~500ms after, 5-frame fades.
  const before = Math.round(0.2 * fps);
  const after = Math.round(0.5 * fps);
  let tip: { label: string; opacity: number } | null = null;
  for (const c of clicks) {
    const start = c.frame - before - 5;
    const end = c.frame + after + 5;
    if (frame >= start && frame <= end) {
      tip = { label: c.label, opacity: interpolate(frame, [start, start + 5, end - 5, end], [0, 1, 1, 0], clamp) };
    }
  }

  return (
    <div style={{ position: "absolute", left: x - 2, top: y - 2, pointerEvents: "none", zIndex: 1000, opacity: fadeIn * fadeOut }}>
      <svg
        width={20}
        height={28}
        viewBox="0 0 20 28"
        style={{ transform: `scale(${scale})`, transformOrigin: "2px 2px", filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.28))", display: "block" }}
      >
        <path d="M2 2 L2 23 L7.2 18.4 L10.6 26 L14 24.5 L10.7 17 L17.5 17 Z" fill="#FFFFFF" stroke="#1F2937" strokeWidth={1.6} strokeLinejoin="round" />
      </svg>
      {tip ? (
        <div
          style={{
            position: "absolute",
            left: 28,
            top: 4,
            background: "#1F2937",
            color: "#FFFFFF",
            fontFamily: "system-ui, -apple-system, sans-serif",
            fontSize: 14,
            fontWeight: 600,
            padding: "5px 10px",
            borderRadius: 999,
            whiteSpace: "nowrap",
            opacity: tip.opacity,
          }}
        >
          {tip.label}
        </div>
      ) : null}
    </div>
  );
}
