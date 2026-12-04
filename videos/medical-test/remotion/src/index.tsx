import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {SunFrame} from './SunFrame';

registerRoot(() => <Composition id="SunFrame" component={SunFrame} width={1080} height={1920} fps={30} durationInFrames={1} />);
