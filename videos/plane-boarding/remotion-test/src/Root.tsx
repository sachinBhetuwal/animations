import React from 'react';
import {Audio, Composition, Still, staticFile} from 'remotion';
import {PixiVideo} from './video/PixiVideo';
import {full} from './video/Full';
import {Hook} from './Hook';
import {PixiStill} from './kit/PixiStill';
import {cast} from './stills/Cast';
import {bin} from './stills/Bin';
import {race} from './stills/Race';
import {aisle} from './stills/Aisle';
import {poster} from './stills/Poster';

const S = {width: 1080, height: 1920};
export const Root: React.FC = () => (
  <>
    <Composition id="Full" component={() => <><PixiVideo draw={full} /><Audio src={staticFile('voice.wav')} /></>}
      durationInFrames={2100} fps={30} width={720} height={1280} />
    <Composition id="Hook" component={Hook} durationInFrames={300} fps={30} width={720} height={1280} />
<Still id="Poster" component={() => <PixiStill build={poster} />} {...S} />
    <Still id="Aisle" component={() => <PixiStill build={aisle} />} {...S} />
    <Still id="Race" component={() => <PixiStill build={race} />} {...S} />
    <Still id="Bin" component={() => <PixiStill build={bin} />} {...S} />
    <Still id="Cast" component={() => <PixiStill build={cast} />} {...S} />
  </>
);
