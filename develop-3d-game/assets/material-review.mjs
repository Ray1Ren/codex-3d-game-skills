// Pass an isolated scene or one subtree. pause updates and reset temporal history
// in capture(label) before rendering. Each call should save its own image.
function* materials(root) {
  const set = new Set();
  root.traverse(o => {
    if (!o.isMesh || !o.material) return;
    for (const m of [].concat(o.material)) if (m) set.add(m);
  });
  yield* set;
}

export function loadedMaterials(root) {
  return [...materials(root)].map(m => ({
    name:m.name, id:m.uuid, type:m.type, side:m.side, alphaTest:m.alphaTest,
    maps:["map","normalMap","roughnessMap","metalnessMap","alphaMap","aoMap"]
      .filter(k=>m[k]).map(k=>[k,m[k].channel,m[k].colorSpace]),
    roughness:m.roughness, normalScale:m.normalScale?.toArray(),
    uniforms:Object.keys(m.uniforms ?? {})
  }));
}

// Offline diagnostic for one TRIANGLES group. Compare exact local positions
// instead of vertex IDs so coincident faces split at UV seams still match.
export function reversedFaces(geometry, start=0, count) {
  const p = geometry.getAttribute("position"), idx = geometry.index;
  const size = idx ? idx.count : p.count;
  count ??= size-start;
  if (![start,count].every(Number.isSafeInteger) || start<0 || count<0 ||
      start+count>size || count%3) throw new RangeError("invalid triangle range");
  const point = i => {
    const k = idx ? idx.getX(i) : i;
    return [p.getX(k),p.getY(k),p.getZ(k)].join(",");
  };
  const pending = new Map();
  let pairs=0, repeatedCorners=0;
  for (let i=start; i<start+count; i+=3) {
    let a=point(i), b=point(i+1), c=point(i+2);
    if (a===b || b===c || a===c) { repeatedCorners++; continue; }
    if (b<a && b<c) [a,b,c]=[b,c,a];
    else if (c<a && c<b) [a,b,c]=[c,a,b];
    const key = [a,b,c].join("/"), rev = [a,c,b].join("/");
    if (pending.get(rev)) {
      pairs++;
      pending.set(rev,pending.get(rev)-1);
    } else pending.set(key,(pending.get(key)??0)+1);
  }
  return {triangles:count/3, pairs, repeatedCorners};
}

// Each variant describes a single scalar or vector to zero on a set of materials.
// Use for e.g. normalScale or ShaderMaterial uniforms. Never mutate shared textures.
export async function compareMaterials(root, variants, capture) {
  const all = [...materials(root)];
  const labels = new Set(["full","repeat"]);
  const passes = variants.map(({label, select = () => true, property, uniform}) => {
    if (!label || labels.has(label) || !!uniform === !!property)
      throw new Error("use unique labels and exactly one property or uniform");
    labels.add(label);
    const slots = [];
    for (const m of all.filter(select)) {
      const owner = uniform ? m.uniforms?.[uniform] : m;
      const key = uniform ? "value" : property;
      if (!owner || owner[key] == null) continue;
      const v = owner[key];
      if (!(Number.isFinite(v) || (v.clone && v.copy && v.setScalar)))
        throw new Error("expected scalar or mutable vector for " + label);
      slots.push([owner, key]);
    }
    if (!slots.length) throw new Error("no matching bindings for " + label);
    return {label, slots};
  });
  await capture("full");
  for (const {label,slots} of passes) {
    const saved = [];
    try {
      for (const [owner,key] of slots) {
        const v = owner[key];
        if (typeof v === "number") {
          saved.push(()=>{owner[key]=v;});
          owner[key] = 0;
        } else {
          const value = v.clone();
          saved.push(()=>v.copy(value));
          v.setScalar(0);
        }
      }
      await capture(label);
    } finally {
      for (const restore of saved.reverse()) restore();
    }
  }
  await capture("repeat");
}
