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
  float t = cover ? 10.7f : frame;
  bool swing = t >= 4;
  float angle =
      swing ? (.54f * ease(t, 6.28, 8.09) - 1.11f * ease(t, 8.70, 10.73) +
               1.08f * ease(t, 11.36, 13.2) - .51f * ease(t, 13.41, 15.47))
            : .59f * ease(t, .05, 1.49) * (1 - ease(t, 3.03, 3.96));
  float sway =
      swing ? .052f * sin(6 * (t - 6.26)) * bump(t, 6.26, 6.87, 13.5, 15.96)
            : angle;
  V o{0, 0, 0};
  float height =
      swing ? .925f
            : min(.949f, 1.236f - 1.177f * tanf(.59f * ease(t, .05, 1.49)));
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
    for (int j = 0; j < 23; j++) {
      float born = .78f + .032f * j, dt = t - born;
      if (dt < 0)
        continue;
      float q = .59 * ease(born, .05, 1.49);
      V tip = turnY({1.235f, .047f * sinf(j * 5), 1.26f}, q);
      V drop = tip + V{1.38f * dt, .17f * sinf(j * 7) * dt,
                       .45f * dt - 9.8f * dt * dt};
      V local = turnY(drop, -angle);
      if (drop.z >= -5.92f && (local.z >= -3.065f || local.x > 4.39f)) {
        float radius = .090f + .032f * sinf(j * 2.3f);
        orb(drop, {radius, radius, radius * (1 + 2.4f * dt)}, espresso, 16);
      }
    }
    float k = ease(t, 1.58, 2.74);
    if (k > .01) {
      int begin = p.size();
      orb({2.84f, 0, -5.982f}, {.86f * k, 1.15f * k, .036}, espresso, 32);
      for (int j = 0; j < 11; j++)
        orb(V{2.84f, 0, -5.983f} + polar(2.4 * j) * 1.17 * k,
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
    return {{0, 0, -.89}, .51, .36, 8.9, 7};
  if (t < 1.92)
    return {{.44, 0, .35},
            .37f - .27f * ease(t, 0, 1.92),
            .57,
            4.85f + .96f * ease(t, .65, 1.92),
            9};
  if (t < 4)
    return {
        {1.03, -.21, -2.49}, .295f + .37f * ease(t, 1.93, 4), .32, 9.28f, 7};
  if (t < 6.25)
    return {{0, -1.67, -.18},
            -.81f + .55f * ease(t, 4, 6.25),
            .17,
            4.63f - .76f * ease(t, 4, 6.25),
            7};
  if (t < 8.75)
    return {{0, 0, -.76f},
            .56f - .57f * ease(t, 6.25, 8.75),
            .27,
            9.73f - .93f * ease(t, 6.25, 8.75),
            6};
  if (t < 11.25)
    return {
        {0, -.3, -.94}, -.16f - .37f * ease(t, 8.75, 11.25), .135, 8.84f, 7};
  if (t < 13.37)
    return {{0, 0, .72}, -.42f + .76f * ease(t, 11.25, 13.37), .74, 4.66f, 8};
  return {{0, 0, -1.07},
          .54f - .28f * ease(t, 13.37, 16),
          .28,
          10.3f - 2.14f * ease(t, 13.37, 16),
          7};
}
