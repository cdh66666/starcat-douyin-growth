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
// Sock toes slide underneath the slipper vamp. The heel remains visible.
void wakeUp(V center, float into, float spin) {
  if (into <= 0)
    return;
  V o = center + V{0, -4.7f * (1 - into), 2.98f * (1 - into)};
  int st = p.size();
  V ankle = o - Y * 1.51;
  orb(o - Y * .943f + Z * .86, {.835, 1.42, .446}, ivory);
  orb(ankle + Z * .99, {.767, .774, .62}, ivory);
  cyl(ankle + Z * 2, .69, 2.05, ivory, .192);
  for (float z : {1.67f, 1.95f})
    cyl(ankle + Z * z, .703, .139, coral, .034);
  cyl(ankle + Z * 13.33, 1.01, 21.62, navy, .226);
  cyl(ankle + Z * 2.69, 1.021, .36, lilac, .092);
  for (int k = 0; k < 12; k++) {
    V w = ankle + polar(tau * k / 12) * 1.002;
    line(w + Z * 2.97, w + Z * 23.5, .047, lilac);
  }
  for (int j = st; j < (int)p.size(); j++) {
    auto rz = [&](V v) {
      return polar(spin) * v.x + polar(spin + pi / 2) * v.y + Z * v.z;
    };
    p[j] = center + rz(p[j] - center);
    n[j] = rz(n[j]);
  }
}
Camera episode(float frameTime) {
  bool cover = frameTime >= 16;
  float t = cover ? 1.0f : frameTime;
  float run = 7.3 * ease(t, 4.14, 5.87) + 16 * ease(t, 5.87, 9.93);
  float first =
      bump(t, .83, 1.02, 1.21, 1.52) + bump(t, 14.02, 14.24, 14.41, 14.68);
  float height = 2.02 + .61 * ease(t, 3.61, 4.15);
  V o{run, 0, height};
  float shake = 1 - ease(t, .88, 1.02) + bump(t, 2.78, 2.9, 14.02, 14.18);
  bool snooze = (t > 1.0 && t < 2.83) || t >= 14.22;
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
    int digits[] = {0, 7, 0, int(clamp((t - 1.90f) * 5.6f, 0.f, 5.f))};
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
  // The finger misses on the second try. Finish by pressing for real
  // only once both feet have reached the slippers.
  float contact = height + 1.61f - .126f * first;
  float a = ease(t, .0, .83), b = ease(t, 1.52, 2.18);
  if (t < 2.25 || cover)
    pointHand(
        {-.86f * (1 - a) - .45f * b, 0, contact + 2.57f * (1 - a) + 4.72f * b},
        1.02, -.215f + .19f * a, lilac);
  if (t >= 2.25 && t < 6.5) {
    float r = ease(t, 2.7, 3.77), d = ease(t, 4.65, 5.23);
    float z = contact + .77f + (1 - r) * 5.86f - 3.95f * d +
              6.3f * ease(t, 5.4, 6.26);
    pointHand({-.71f * (1 - r), 0, z}, 1.02, -.11f, lilac);
  }
  if (t >= 12.58) {
    float k = ease(t, 13.03, 14.02), out = ease(t, 14.68, 15.46);
    pointHand({run + 1.5f * (1 - k + out), 0, contact + 5.66f * (1 - k + out)},
              1.02, .18f - .18f * k, lilac);
  }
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

  wakeUp({21.68f, -4.36f, 0}, ease(t, 10.24, 11.25), -.18f);
  wakeUp({24.59f, -4.42f, 0}, ease(t, 11.13, 12.14), .15f);
  if (cover)
    return {o + V{-.056, -.49, 1.54}, .204, .241, 6.31, 6};
  if (t < 1.88)
    return {o + V{0, -.38, 1.1f}, -.36f + .34f * ease(t, 0, 1.88), .204,
            6.56f - 1.01f * ease(t, 0, 1.21), 5};
  if (t < 2.95)
    return {o - Y * 1.16f, .13f - .29f * ease(t, 1.88, 2.95), .012,
            4.57f + .66f * ease(t, 1.88, 2.95), 7};
  if (t < 3.68)
    return {o + Z * 1.16, .31f, .255, 6.8f, 5};
  if (t < 4.56)
    return {{run - .21f, 0, 1.65},
            .32,
            .084,
            6.21f + .65f * ease(t, 3.76, 4.56),
            6};
  if (t < 6.08)
    return {{run * .47f - .21f, 0, 2.83},
            -.043,
            .195,
            8.16f + 4.95f * ease(t, 4.56, 5.64),
            5};
  if (t < 8.25)
    return {o + V{.24, -.36, -.36}, .742f - .52f * ease(t, 6.08, 8.25), .124,
            6.89f + .65f * ease(t, 6.08, 8.25), 8};
  if (t < 10.25)
    return {{run + .61f, -1.55f, 1.23f},
            -.59f + .61f * ease(t, 8.25, 10.25),
            .885,
            10.02,
            6};
  if (t < 12.73)
    return {{23.16, -3.77f, 1.68f},
            1.05f + .058f * ease(t, 10.25, 12.73),
            .772,
            11.36f - .66f * ease(t, 10.25, 12.73),
            5};
  if (t < 14.84)
    return {o + V{-.21, -.44f, 1.23f}, -1.07, .39, 5.70f, 5};
  return {
      {23.01, -2.89, 1.74}, -1.11f, .62, 10.51f - .64f * ease(t, 14.84, 16), 5};
}
