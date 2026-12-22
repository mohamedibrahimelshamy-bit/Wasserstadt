// The short films of the site (assets/film) are there twice: as .mp4, and as .webm for browsers that cannot play it
const v = document.createElement('video');
const can = (type) => v.canPlayType?.(type) === 'probably';
export const suffix = can('video/mp4; codecs="avc1.64001f"') ? '.mp4' : can('video/webm; codecs="vp9"') ? '.webm' : '';

// A film with a see-through background: the upper half of its picture holds the colours, the lower half says how solid each
// point is. Gives back a canvas to put on the page and play(), which ends with the film; or nothing, if that does not work here.
export function clearFilm(src) {
  if (!suffix) return null;
  const film = document.createElement('video'), canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false, depth: false, stencil: false });
  if (!gl) return null;
  film.muted = film.playsInline = film.disableRemotePlayback = true;
  for (const a of ['muted', 'playsinline']) film.setAttribute(a, '');
  film.preload = 'auto';
  film.src = src + suffix;
  film.load();
  const part = (type, text) => { const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); return s; };
  const program = gl.createProgram();
  gl.attachShader(program, part(gl.VERTEX_SHADER, 'attribute vec2 p; varying vec2 u; void main() { u = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }'));
  gl.attachShader(program, part(gl.FRAGMENT_SHADER, 'precision mediump float; uniform sampler2D film; varying vec2 u; void main() { float y = clamp(u.y, 0.002, 0.998) * 0.5; float a = smoothstep(0.02, 0.98, texture2D(film, vec2(u.x, y)).g); gl_FragColor = vec4(texture2D(film, vec2(u.x, y + 0.5)).rgb * a, a); }'));
  gl.bindAttribLocation(program, 0, 'p');
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, name, value);
  const ready = new Promise((ok) => { film.addEventListener('canplaythrough', ok, { once: true }); film.addEventListener('error', () => ok('error'), { once: true }); });
  function draw() {
    if (!canvas.width || canvas.width !== film.videoWidth) { canvas.width = film.videoWidth; canvas.height = film.videoHeight / 2; gl.viewport(0, 0, canvas.width, canvas.height); }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, film);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function play(first) { // first: is called with the first picture
    return new Promise((ok) => {
      let going = true, shown = false;
      const each = film.requestVideoFrameCallback ? (f) => film.requestVideoFrameCallback(f) : (f) => requestAnimationFrame(f);
      const step = () => {
        if (film.readyState > 1) { draw(); if (!shown) { shown = true; first(); } }
        if (going) each(step);
      };
      film.addEventListener('ended', () => { going = false; draw(); ok(); }, { once: true });
      each(step);
      film.play().catch(ok);
    });
  }
  return { canvas, ready, play };
}
