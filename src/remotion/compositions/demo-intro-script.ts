// Narration for the 30-second demo intro. One scene = one clip = one visual beat.
// Audience: hackathon judges. Hard exclusions (never in narration, captions or UI):
// competitor names, superiority claims ("best", "first", "only"), claims of clinical
// validation or accuracy, real patient data, em-dashes.

export const SCENE_ORDER = ["enlace", "why", "what", "how", "close"] as const;
export type SceneKey = (typeof SCENE_ORDER)[number];

export const NARRATION: Record<SceneKey, string> = {
  enlace: "When a patient leaves the hospital, the next place of care has to be the right one. This is Enlace.",
  why: "A bed and a star rating don't answer the discharge nurse's question: can this team safely take over this patient's care?",
  what: "Hospitals send the referral once. Facilities that can deliver the care plan answer with an offer.",
  how: "Agents read each profile, cite public CMS data, and flag the gaps. The nurse approves; the agent does not decide.",
  close: "Safer placement, an agreed care plan, and a family that hears what changed.",
};

export const VO_FILES: Record<SceneKey, string> = {
  enlace: "voiceover/demo-intro/enlace.mp3",
  why: "voiceover/demo-intro/why.mp3",
  what: "voiceover/demo-intro/what.mp3",
  how: "voiceover/demo-intro/how.mp3",
  close: "voiceover/demo-intro/close.mp3",
};
