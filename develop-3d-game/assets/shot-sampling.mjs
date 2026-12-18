// Reproducible offline perspective-camera samples. Scene units are metres.
// Time is frame centre plus a centred shutter interval, including at frame 0.
function radicalInverse(i, base) {
  let f = 1, value = 0;
  while (i > 0) {
    f /= base;
    value += (i % base)*f;
    i = Math.floor(i/base);
  }
  return value;
}

export function* shotSamples({frame, fps, count, shutter=180, apertureRadius=0, seed=0}) {
  if (![frame,count,seed].every(Number.isSafeInteger) || count < 1 || seed < 0 ||
      ![fps,shutter,apertureRadius].every(Number.isFinite) || fps <= 0 ||
      shutter < 0 || shutter > 360 || apertureRadius < 0) throw new RangeError("invalid shot");
  for (let i=0; i<count; i++) {
    const k = i+seed+1;
    const angle = 2*Math.PI*radicalInverse(k,3);
    const radius = count===1 ? 0 : apertureRadius*Math.sqrt(radicalInverse(k,2));
    yield {
      time: (frame+((i+.5)/count-.5)*shutter/360)/fps,
      lensX: radius*Math.cos(angle), lensY: radius*Math.sin(angle),
      pixelX: count===1 ? 0 : radicalInverse(k,5)-.5,
      pixelY: count===1 ? 0 : radicalInverse(k,7)-.5,
      weight: 1/count
    };
  }
}

// Pass an unparented THREE.PerspectiveCamera evaluated at sample.time,
// with its normal projection already set. Return a fresh camera per sample.
// NDC signs: +X right and +Y up. Off-axis projection keeps z=-focus sharp.
export function sampleCamera(base, sample, focus, width, height) {
  if (!base.isPerspectiveCamera || base.parent ||
      ![focus,width,height].every(v=>Number.isFinite(v) && v>0))
    throw new RangeError("expected unparented perspective camera, positive depth and size");
  const camera = base.clone(false);
  camera.translateX(sample.lensX);
  camera.translateY(sample.lensY);
  const e = camera.projectionMatrix.elements;
  e[8] -= e[0]*sample.lensX/focus + 2*sample.pixelX/width;
  e[9] -= e[5]*sample.lensY/focus + 2*sample.pixelY/height;
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
  camera.updateMatrix();
  camera.updateMatrixWorld(true);
  return camera;
}
