// Metres, Y up, centred root at (0,0,0), tip along local +Z.
// Pass the project's THREE namespace. No renderer or global state required.
export function broadleaf(THREE, {
  length = .48, width = .19, age = .55, phase = 0, rows = 24, sides = 5,
  splits = [] // e.g. [{row: 12, side: -1, inset: 2}] leaves 2 half-grid steps intact
} = {}) {
  if (![length,width,age,phase].every(Number.isFinite) || length <= 0 || width <= 0 ||
      age < 0 || age > 1 || !Number.isInteger(rows) || rows < 4 ||
      !Number.isInteger(sides) || sides < 2) throw new RangeError("invalid leaf dimensions");
  const tears = new Map();
  for (const {row, side, inset = 1} of splits) {
    if (!Number.isInteger(row) || row <= 0 || row >= rows || ![-1,1].includes(side) ||
        !Number.isInteger(inset) || inset < 1 || inset >= sides)
      throw new RangeError("split must start outside central midrib, inside leaf");
    tears.set(row + "/" + side, inset);
  }
  const vertices = new Map(), p = [], uv = [], blade = [], indices = [];
  function vertex(i, j, after) {
    const inset = tears.get(i + "/" + Math.sign(j)) ?? sides;
    const gap = Math.max(0, (Math.abs(j) - inset) / (sides - inset || 1));
    const key = [i, j, gap ? after : false].join("/");
    if (vertices.has(key)) return vertices.get(key);
    const t = (i + (after ? 1 : -1)*.32*gap) / rows, s = j / sides;
    const arc = Math.sin(Math.PI*t);
    const half = width*.5*(.035+.965*Math.pow(Math.max(0,arc), .78));
    const wave = Math.sin(18*t + phase + .7*s);
    const x = half*s*(1+.045*wave) + .04*width*arc*Math.sin(phase+4*t);
    const y = length*(.135*arc - .27*age*t*t)
        + half*(.28*s*s - .11*Math.abs(s) + .16*s*Math.sin(phase+5*t)
                + .055*wave*s*s + .13*gap*(after ? 1 : -1));
    const z = length*t + .055*half*Math.abs(s);
    vertices.set(key, p.length/3);
    p.push(x, y, z);
    uv.push(.5+.5*s, t);
    blade.push(t, s); // independent of atlas coordinates
    return p.length/3-1;
  }
  for (let i=0; i<rows; i++) for (let j=-sides; j<sides; j++) {
    const a=vertex(i,j,true), b=vertex(i+1,j,false);
    const c=vertex(i+1,j+1,false), d=vertex(i,j+1,true);
    indices.push(a,b,c, a,c,d);
  }
  const g = new THREE.BufferGeometry();
  for (const [key, values, size] of [["position",p,3],["uv",uv,2],["blade",blade,2]])
    g.setAttribute(key, new THREE.Float32BufferAttribute(values, size));
  g.setIndex(indices);
  g.computeVertexNormals();
  g.computeBoundingSphere();
  return g;
}

// One repeatable, jittered candidate per world cell. Supply a continuous density
// field plus a hard exclusion mask through density(x,z). Keep cell size fixed.
export function* sow({ix, iz, nx, nz, cell, seed=1, density}) {
  if (![ix,iz,nx,nz,seed].every(Number.isSafeInteger) || nx < 1 || nz < 1 ||
      !Number.isFinite(cell) || cell <= 0) throw new RangeError("invalid cell range");
  for (let i=ix; i<ix+nx; i++) for (let j=iz; j<iz+nz; j++) {
    let state = Math.imul(i,73856093) ^ Math.imul(j,19349663) ^ seed;
    function unit() {
      state = (state + 0x9e3779b9) | 0;
      let v = Math.imul(state ^ (state >>> 16), 0x7feb352d);
      v = Math.imul(v ^ (v >>> 15), 0x846ca68b);
      return ((v ^ (v >>> 16)) >>> 0) / 4294967296;
    }
    const x=cell*(i+.1+.8*unit()), z=cell*(j+.1+.8*unit());
    if (unit() < density(x,z)) yield {id:[seed,i,j].join("/"), x,z,
      yaw:2*Math.PI*unit(), scale:.8+.4*unit(), phase:2*Math.PI*unit(), age:unit()};
  }
}
