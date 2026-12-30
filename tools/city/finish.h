// Lighting extension for close industrial work, opt-in. Linear light before the
// film curve.
bool outside = false;
float timeOfShot = 0, carBase = 0, stackBase = 0;
float grainAt(V g, float pitch) {
  int x = int(floorf(g.x * pitch)), y = int(floorf(g.y * pitch)),
      z = int(floorf(g.z * pitch));
  return float(hash32(unsigned(x) * 79001u + unsigned(y) * 38299u +
                      unsigned(z) * 953431u) &
               65535u) /
             65535.f -
         .5f;
}
V surface(V p, V normal, V view, V reflection, V origin, float depth, Mat mat,
          V base) {
  if (mat.emit > 0)
    return base;
  V g = p;
  if (!outside && fabsf(p.y) < .87 && p.z < 6.58)
    g.z -= p.x < 0 ? carBase : stackBase;
  // Fine powder coat, directional brushing and a little exposed metal on
  // bevels.
  float grain = grainAt(g, 173), variation = grainAt(g, 31);
  float cut = 1 - max({fabsf(normal.x), fabsf(normal.y), fabsf(normal.z)});
  float detail = sat(1.34f - depth * .065f);
  float brush = grainAt({g.x * .024f, g.y * .014f, g.z}, 430);
  float oxide =
      sat((grain + .72f * variation - .5f) * 3.1f) * sat(7 * cut) * detail;
  float rough = mat.metal;
  base = base * (1 + detail * (.093f * grain + .054f * variation +
                               .185f * brush * rough));
  base = base + V{.25, .265, .27} * (oxide * .49f);
  // One reflected visibility ray. Reflect nearby coloured panels and
  // luminaires.
  if (depth < 15 && (rough > .59f || mat.gloss > 124 || normal.z > .94f)) {
    RTCRayHit h{};
    h.ray = {origin.x,
             origin.y,
             origin.z,
             .002f,
             reflection.x,
             reflection.y,
             reflection.z,
             0,
             19,
             ~0u,
             0,
             0};
    h.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &h);
    float fr = pw(sat(1 + view.dot(normal)), 2);
    V env = V{.09, .23, .396} * (.46 + sat(reflection.z));
    if (h.hit.geomID != RTC_INVALID_GEOMETRY_ID) {
      auto q = m[h.hit.primID];
      float coat =
          sat(-reflection.dot(V{h.hit.Ng_x, h.hit.Ng_y, h.hit.Ng_z}.norm()));
      env = q.c * ((.38 + .48 * coat + max(0.f, q.emit) * .51) /
                   (1 + .19 * h.ray.tfar));
    }
    float k =
        (.038f + .205f * rough + .23f * fr) * (mat.gloss > 124 ? 1.35f : 1.f);
    base = base * (1 - k) + env * k;
  }
  if (!outside) {
    // Cool edge source, amber floor bounce and local spill near the illuminated
    // frame.
    float rim = pw(sat(1 + view.dot(normal)), 1);
    float z = p.z - carBase;
    float c =
        .64f / (1 + 7 * sq(z - 1.59f) + 2 * sq(p.x + 1.1f) + .61f * sq(p.y));
    V rig = V{.126, .532, .854} * (.75f * sat(normal.x) + .62f * rim) +
            V{.34, .168, .055} * sat(-normal.z);
    base = base * V{.67, .774, .921} +
           rig * (mat.c * .42 + W * (.046 + rough * rim * .44)) +
           V{.77, .91, 1} * mat.c * (c * sat(normal.z));
    float d = (p.x - 1.1f) * (p.x - 1.1f) + sq(p.y + .411f) +
              sq(p.z - stackBase - .58f);
    base = base + V{.008, .106, .138} * (.61f / (1 + d * 2.15f));
    if (p.y > 1.32)
      base = base * .72f;
  } else {
    // Light bounce on the pavement around the completed lamp blocks.
    if (p.z < .41f && timeOfShot > 35.5f) {
      float dx =
          max(0.f,
              max(137.94f - p.x,
                  p.x - min(147.73f, 137.94f + 5.43f * (timeOfShot - 35.59f))));
      float pool = 1 / (1 + 1.22f * sq(p.y - 1.56f) + 3 * dx * dx);
      base = base + V{1, .444, .106} * (.88f * pool * sat(normal.z));
    }
    base = base * V{.84, .902, .972};
  }
  return base;
}
