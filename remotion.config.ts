// Remotion CLI settings for the demo intro video (npm run video:studio / video:render).
import { Config } from "@remotion/cli/config";

Config.setEntryPoint("src/remotion/index.ts");
Config.setPublicDir("remotion-assets");
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
