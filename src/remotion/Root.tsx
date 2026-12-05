import { Composition } from "remotion";
import { calculateDemoIntroMetadata, computeTimeline, DEFAULT_VO_SECONDS, DemoIntro, FPS } from "./compositions/DemoIntro";

/** Remotion CLI root (npm run video:studio / video:render). */
export function RemotionRoot() {
  return (
    <Composition
      id="DemoIntro"
      component={DemoIntro}
      width={1920}
      height={1080}
      fps={FPS}
      durationInFrames={computeTimeline(DEFAULT_VO_SECONDS).TOTAL}
      defaultProps={{ voSeconds: DEFAULT_VO_SECONDS }}
      calculateMetadata={calculateDemoIntroMetadata}
    />
  );
}
