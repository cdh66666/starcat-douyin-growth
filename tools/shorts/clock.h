void digit(V o, int d, Mat glow) {
  int glyph[] = {0x3f, 6, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 7, 0x7f, 0x6f};
  for (int i = 0; i < 7; i++) {
    float xs[] = {0, .29, .29, 0, -.29, -.29, 0},
          zs[] = {.56, .28, -.28, -.56, -.28, .28, 0};
    box(o + X * xs[i] + Z * zs[i],
        i % 3 ? V{.115, .045, .46} : V{.499, .045, .108},
        (glyph[d] >> i) & 1 ? glow : ink, .021);
  }
}
void slippers(V c, Mat color, float spin) {
  int st = p.size();
  orb(c + Z * .215, {1.27, 2.49, .231}, ivory, 40);
  orb(c + Z * .27, {1.20, 2.41, .23}, color);
  orb(c + Y * .82 + Z * .53, {1.18, 1.45, .78}, color);
  orb(c - Y * .15 + Z * .658, {.92, .51, .414}, navy);
  for (int i = -1; i <= 1; i += 2) {
    orb(c + V{.44f * i, .69, 1.28}, {.18, .22, .11}, snow, 18);
    orb(c + V{.44f * i, .644, 1.363}, {.091, .11, .048}, ink, 16);
  }
  orb(c + V{0, .24, 1.24}, {.16, .11, .075}, rose, 16);
  for (int j = st; j < (int)p.size(); j++) {
    auto spinV = [&](V v) {
      return polar(spin) * v.x + polar(spin + pi / 2) * v.y + Z * v.z;
    };
    p[j] = c + spinV(p[j] - c);
    n[j] = spinV(n[j]);
  }
}
Camera episode(float frameTime) {
  bool cover = frameTime >= 16;
  float t = cover ? 6.45f : frameTime;
  float run = 6.8 * ease(t, 5.58, 7.43) + 12.2 * ease(t, 7.43, 10.64) +
              4.3 * ease(t, 11.1, 12.6);
  float first = bump(t, 1.41, 1.65, 1.75, 2.02),
        second = bump(t, 6.51, 6.98, 7.16, 7.59);
  float height = 2.02 + .61 * ease(t, 4.45, 5.42);
  V o{run, 0, height};
  float shake = (1 - ease(t, 1.4, 1.56)) + bump(t, 3.7, 3.88, 4.36, 4.6) +
                ease(t, 12.8, 13.03);
  bool snooze = t > 1.59 && t < 3.67;
  // The clock's wheels roll by the distance travelled.
  for (float s : {-1.f, 1.f}) {
    V hub{run + s * 1.47f, 0, .842f};
    beam(hub, hub + V{-.3f * s, 0, height - 1.01f}, .41, .49, steel);
    cyl(hub, .835, .84, rubber, .114, 56, 0, Y);
    for (int j = 0; j < 20; j++) {
      float a = j * tau / 20 + run / .838f;
      V q = turnY(Z * .82f, a);
      int h = p.size();
      box(hub + q, {.103, .71, .061}, ink, .02);
      rotateSince(h, hub + q, a);
    }
    cyl(hub - Y * .39, .581, .13, amber, .049, 48, 0, Y);
    cyl(hub - Y * .47, .40, .068, ink, .02, 48, 0, Y);
    for (int j = 0; j < 3; j++) {
      V d = turnY(X * .285, run / .84 + j * tau / 3);
      cyl(hub + d - Y * .519, .086, .046, ivory, .012, 16, 0, Y);
    }
    cyl(hub - Y * .54, .164, .069, chrome, .013, 24, 0, Y);
  }
  box(o, {4.71, 1.95, 2.47}, butter, .485);
  box(o - Y * .823, {4.42, .49, 2.17}, coral, .231);
  box(o - Y * 1.024, {4.22, .27, 1.99}, glass, .132);
  Mat glow = snooze ? mint : ice;
  for (int i = 0; i < 4; i++) {
    int digits[] = {0, 7, 0, t > 1.59 ? 5 : 0};
    digit(o + X * (-1.449f + i * .89f + (i >= 2 ? .23f : 0)) - Y * 1.17,
          digits[i], glow);
  }
  for (float s : {-1.f, 1.f}) {
    cyl(o - Y * 1.17 + Z * (.259 * s), .075, .05, glow, .013, 24, 0, Y);
    for (int j = 0; j < 5; j++)
      box(o + V{s * 2.356f, 0, j * .21f - .42f}, {.043, .74, .10}, ink, .018);
    V h = o + V{1.54f * s, 0, 1.64f + .072f * shake * sinf(t * 52) * s};
    line(o + Z * .88 + X * (1.30 * s), h, .13, alloy);
    int start = p.size();
    orb(h, {.762, .74, .513}, coral);
    cyl(h - Z * .114, .784, .119, brass, .035);
    cyl(h + Z * .518, .166, .13, chrome, .042);
    rotateSince(start, h, s * .24f + shake * .086f * cosf(33 * t));
  }
  cyl(o + Z * 1.28, .649, .169, ink, .034);
  cyl(o + Z * (1.48 - .126 * first), .54, .26, snooze ? mint : coral, .072);
  // A padded test plunger repeats the same stroke at the old position.
  float contact = height + 1.61 - .126 * first;
  float pad = contact + 3.9 * (1 - ease(t, .48, 1.408)) +
              4.8 * ease(t, 2.02, 2.76) - 4.8 * ease(t, 4.54, 5.44) +
              1.52 * bump(t, 4.3, 4.75, 5.57, 6.51);
  pad = pad * (1 - second) + .017 * second;
  if (t >= 4.5)
    pad =
        max(pad, contact + 1.1f * (1 - second)) * (1 - second) + .018 * second;
  cyl({0, 0, pad + .28f}, .64, .56, navy, .12);
  cyl({0, 0, pad + .63f}, .67, .17, steel, .039);
  cyl({0, 0, pad + .84f}, .59, .33, aqua, .055);
  cyl({0, 0, pad + 6}, .25, 10.1, chrome, .04);
  floorboards(0, wood);
  windowWall(15, navy, Mat{{.27, .46, .74}, 0, 12, .76});
  for (int i = 0; i < 6; i++) {
    V v{float(4 * i - 5), 8, 0};
    box(v + Z * 1.19, {4, 4.84, 2.36}, navy, .15);
    box(v + Z * 2.11, {3.89, 4.86, 1.66}, teal, .235);
  }
  box({5, 8, 3.18}, {25, 5.12, 1.11}, ivory, .42);
  box({4, 7, 3.88}, {21, 6.54, 1.19}, lilac, .48);
  for (int j = 0; j < 10; j++)
    box({float(2 * j - 5), 3.71, 3.83}, {.32, .094, .8}, navy, .04);
  plant({22, 9, 0}, 1.72, ivory);
  slippers({21.68f, -4.36f, 0}, aqua, -.18);
  slippers({24.59f, -4.42f, 0}, aqua, .15);
  if (cover)
    return {o + V{-.55, -.6, .13}, .44, .22, 6.69, 7};
  if (t < 2.6)
    return {o + V{0, -.52, .6}, -.39f + .21f * t, .2,
            6.6f - 1.46f * ease(t, 0, 1.65), 8};
  if (t < 4.45)
    return {o - Y * 1.02f, .24f - .21f * (t - 2.6f), .07,
            4.89f + .4f * ease(t, 3.6, 4.45), 9};
  if (t < 5.75)
    return {{run, 0, 1.07}, -.47f + .34f * ease(t, 4.45, 5.75), .075f, 5.4f, 7};
  if (t < 7.75)
    return {{run * .45f, 0, 2.55f},
            .065,
            .19,
            8.5f + 3.32f * ease(t, 5.75, 7.25),
            5};
  if (t < 10.75)
    return {o + V{.26, -.43, -.2}, .68f - .45f * ease(t, 7.75, 10.75), .12,
            6.93f + .58f * sin(t * 2), 10};
  if (t < 13.25)
    return {{run - .54f, -1.89f, 1.23f},
            -.57f + .61f * ease(t, 10.75, 13.25),
            .94f,
            10.48f,
            5};
  return {{run, -1.87f, 1.98f},
          .40f - .64f * ease(t, 13.25, 16),
          .51f,
          9.28f - 1.94f * ease(t, 13.25, 16),
          7};
}
