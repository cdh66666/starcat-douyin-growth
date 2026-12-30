Mat espresso{{.133, .039, .013}, .025, 94}, crema{{.62, .245, .06}, .01, 85},
    ceramic{{.048, .42, .48}, .12, 101};
void heart(V c, float rad, Mat col) {
  auto curve = [&](float t) {
    return c +
           (X * (16 * powf(sinf(t), 3)) + Z * (13 * cosf(t) - 5 * cosf(2 * t) -
                                               2 * cosf(3 * t) - cosf(4 * t))) *
               rad;
  };
  for (int j = 0; j < 64; j++) {
    V a = curve(tau * j / 64), b = curve(tau * (j + 1) / 64);
    quad(c, a, b, c, col, Y, Y, Y, Y);
  }
}
void mug(V o, float tilt, float level, float t, bool swing) {
  int st = p.size();
  // Glazed beaker with a contrasting silicone jacket and a heart medallion.
  band(o, 0, -2.34, 1.14, -2.34, ivory);
  band(o, 1.14, -2.34, 1.27, -2.25, ceramic);
  band(o, 1.27, -2.25, 1.27, 1.24, ceramic);
  band(o, 1.27, 1.24, 1.174, 1.24, ivory);
  hoop(o + Z * 1.24, 1.222, .053, ivory);
  band(o, 1.174, 1.24, 1.174, -2.19, ivory);
  band(o, 1.174, -2.19, 0, -2.19, ivory);
  for (float h : {-.52f, -1.85f})
    hoop(o + Z * h, 1.285, .038, sand);
  band(o, 1.314, -1.85, 1.314, -.52, wood);
  for (int i = 0; i < 80; i++) {
    V v = polar(tau * i / 80);
    line(o + v * 1.307 - Z * 1.827, o + v * 1.307 - Z * .559, .025, sand);
  }
  V f = o - Y * 1.337 - Z * 1.196;
  cyl(f, .49, .11, ivory, .038, 56, 0, Y);
  heart(f - Y * .063, .021, coral);
  if (swing) {
    cyl(o - Z * 2.423, 1.3, .16, ink, .042);
    cyl(o - Z * 2.57, .97, .21, brass, .062);
    cyl(o - Z * 2.72, .69, .13, alloy, .039);
    for (float s : {-1.f, 1.f}) {
      box(o + Y * (s * 1.409) - Z * 1.155, {.264, .146, 2.67}, dark, .067);
      cyl(o + Y * (s * 1.722), .191, .56, chrome, .025, 36, 0, Y);
    }
    hoop(o, 1.364, .09, brass);
    hoop(o - Z * .207, 1.35, .077, dark);
  }
  // Intersect a level liquid plane with the tilted cylindrical inner wall.
  float slope = tanf(tilt);
  auto liquid = [&](float r, float a) {
    V u = polar(a) * r;
    return o + u + Z * (level + u.x * slope);
  };
  for (int i = 0; i < 96; i++) {
    float a = tau * i / 96, b = tau * (i + 1) / 96;
    quad(liquid(0, a), liquid(1.178, a), liquid(1.178, b), liquid(0, b),
         espresso, Z - X * slope, Z - X * slope, Z - X * slope, Z - X * slope);
    quad(liquid(1.104 + .012 * sinf(9 * a), a) + Z * .005,
         liquid(1.171, a) + Z * .005, liquid(1.171, b) + Z * .005,
         liquid(1.104 + .012 * sinf(9 * b), b) + Z * .005, crema);
  }
  for (int i = 0; i < 38; i++) {
    float a = 2.39 * i + .17 * t, r = 1.04 - .081 * (i % 5);
    float k = .023 + .016 * cosf(i * 8);
    orb(liquid(r, a), {k, k, k * .54f}, crema, 8);
  }
  rotateSince(st, o, tilt);
}
Camera episode(float frame) {
  bool cover = frame >= 16;
  float t = cover ? 8.19f : frame;
  bool swing = t >= 3.25;
  // Matched 1:1 A/B motion: same pivot, initial fill, angular keyframes and
  // lens.
  float trial = swing ? t - 7 : t;
  float tilt = .54f * ease(trial, -.11f, .86f);
  float angle = tilt;
  if (!swing)
    angle *= 1 - ease(t, 2.44, 3.22);
  else
    angle += .31f * bump(t, 4.04, 5.12, 5.28, 6.6) -
             1.02f * ease(t, 9.55, 11.23) + .48f * ease(t, 14.17, 15.77);
  float sway =
      swing ? .036f * sinf(6 * t) * bump(t, 4.05, 4.86, 14.07, 15.92) : angle;
  V o{};
  float height = swing ? .963f : min(.963f, 1.236f - 1.177f * tanf(tilt));
  mug(o, sway, height, t, swing);
  int st = p.size();
  V deck = o - Z * 3.45;
  box(deck, {8.71, 5.14, .52}, navy, .16);
  box(deck + Z * .268, {8.62, 5.1, .115}, ivory, .052);
  box(deck - Y * 2.584, {8.15, .1, .24}, dark, .043);
  for (int j = -13; j <= 13; j++)
    box(deck + V{.285f * j, -2.643f, 0}, {.111, .022, .093},
        swing ? mint : coral);
  for (float s : {-1.f, 1.f}) {
    box(deck + X * (4.08 * s) + Z * .393, {.32, 4.91, .18}, amber, .067);
    if (swing) {
      V h = o + Y * (2.067 * s);
      beam(h - Z * 3.13, h, .382, .335, amber, .079);
      box(h - Z * 2.96, {.87, .65, .33}, steel, .074);
      cyl(h, .423, .49, dark, .048, 48, 0, Y);
      cyl(h + Y * .248 * s, .327, .037, brass, .009, 44, 0, Y);
      cyl(h + Y * .285 * s, .197, .057, chrome, .02, 40, 0, Y);
      cyl(h + Y * .314 * s, .098, .009, ink, 0, 6, 0, Y);
    }
  }
  if (!swing) {
    cyl(o - Z * 2.74, 1.38, .8, dark, .095);
    hoop(o - Z * 2.29, 1.38, .083, amber);
  }
  rotateSince(st, o, angle);
  // A short stream breaks into ballistic drops at the rim of the rigid cup.
  if (!swing) {
    for (int j = 0; j < 18; j++) {
      float born = .356f + .029f * j, dt = t - born;
      if (dt < 0)
        continue;
      float q = .54 * ease(born, -.11, .86);
      V tip = turnY({1.235f, .047f * sinf(j * 5), 1.26f}, q);
      V drop = tip + V{1.60f * dt, .17f * sinf(j * 7) * dt,
                       .45f * dt - 9.8f * dt * dt};
      V local = turnY(drop, -angle);
      if (drop.z >= -5.92f && (local.z >= -3.065f || local.x > 4.39f)) {
        float radius = .126f + .042f * sinf(j * 2.3f);
        for (float side : {-1.f, 1.f}) {
          V d = drop + V{side * .52f * dt,
                         side * dt * (.66f + .31f * sinf(j * 2.7f)),
                         dt * (.64f + .5f * sinf(1.71f * j))};
          if (j % 2 == 0)
            orb(d, {.049, .049, .067}, crema, 10);
        }
        orb(drop, {radius, radius, radius * (1 + 2.4f * dt)}, espresso, 16);
      }
    }
    float k = ease(t, 1.16, 2.00);
    if (k > .01) {
      int begin = p.size();
      orb({3.02f, 0, -5.982f}, {.86f * k, 1.15f * k, .036}, espresso, 32);
      for (int j = 0; j < 11; j++)
        orb(V{3.02f, 0, -5.983f} + polar(2.4 * j) * 1.17 * k,
            V{.14, .092, .035} * (.71 + .24 * sin(j)), espresso, 12);
    }
  }
  floorboards(-6, sand);

  windowWall(12, forest, Mat{{.85, .72, .53}, 0, 22, 1.13});
  plant({-7.64, 5.43, -6}, 1.91, rose);
  for (int j = 0; j < 4; j++) {
    V g{7.57f, 5.21f, -5.46f + j * 1.1f};
    cyl(g, 1.15, 1.03, j % 2 ? ivory : teal, .11);
    hoop(g + Z * .478, 1.13, .042, brass);
  }
  // Fixed base and rear cantilever at the rotation axis
  box({0, 3.62, -5.6}, {7.73, 3.74, .8}, ink, .21);
  box({0, 3.81, -2.66}, {1.9, 1.17, 6.18}, aqua, .21);
  cyl({0, 2.99, 0}, .834, 1.46, dark, .067, 44, 0, Y);
  if (cover)
    return {{.67f, -.14f, -.59}, -.32, .37, 7.98, 8};
  if ((t < 2.34f) || (t >= 7 && t < 9.34f)) {
    float k = ease(trial, .64, 2.29);
    return {{.38f + .115f * k, -.10f, -.11f - 1.12f * k},
            -.20f + .052f * k,
            .47f - .23f * k,
            5.18f + 3.96f * k,
            6};
  }
  if (t < 3.25)
    return {{1.93, 0, -3.66}, .52, .34f + .17f * ease(t, 2.34, 3.25), 7.84, 7};
  if (t < 5.27)
    return {{0, -2.36, 0},
            -.68f + .57f * ease(t, 3.25, 5.27),
            .099,
            4.17f - 1.01f * ease(t, 3.25, 4.68),
            7};
  if (t < 7)
    return {{0, -.68, -1.89},
            .54f - .17f * ease(t, 5.27, 7),
            .034f,
            5.66f + .81f * ease(t, 5.27, 7),
            7};
  if (t < 10.6)
    return {{0, -.25, -1.1}, .17f, .105f, 9.67f, 6};
  if (t < 12)
    return {{0, 0, 1.051},
            -.27f + .52f * ease(t, 10.6, 12),
            .685f,
            3.78f + .35f * ease(t, 10.6, 12),
            6};
  return {{0, 0, -1.06},
          -.58f + .4f * ease(t, 14, 16),
          .38,
          8.97f + .84f * ease(t, 14.15, 16),
          8};
}
