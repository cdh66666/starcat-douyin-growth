Mat fabric{{.105, .248, .37}, .02, 14}, welt{{.29, .54, .67}, .03, 27},
    plum{{.19, .065, .19}, .05, 39};
void earbud(V v, float angle) {
  int start = p.size();
  orb(v, {.623, .556, .60}, snow, 44);
  V q = v + V{0, -.265, -.923};
  cyl(q, .231, 1.46, snow, .08);
  cyl(q - Z * .698, .219, .07, steel, .019);
  cyl(q - Z * .735, .161, .032, ink, .008);
  orb(v + V{0, -.528, .065}, {.26, .033, .075}, ink, 20);
  orb(v + V{0, -.474, -.70}, {.053, .027, .119}, ink, 20);
  for (int i = -1; i <= 1; i++)
    orb(v + V{i * .09f, -.56f, .067}, {.019, .013, .019}, alloy, 10);
  cyl(v + Y * .57, .337, .24, ivory, .057, 32, 0, Y);
  orb(v + Y * .72, {.38, .27, .38}, rubber, 26);
  rotateSince(start, v, angle);
}
void couch(bool section) {
  float size = section ? 8.3 : 15.6;
  float cy = section ? 4.78 : 1.13;
  for (float s : {-1.f, 1.f}) {
    V h{7.98f * s, cy, -3.12};
    box(h, {13.61, size, 6.24}, fabric, .84);
    line({1.29f * s, cy - size * .5f + .82f, -.46},
         {1.29f * s, cy + size * .5f - .8f, -.46}, .067, welt);
    for (int j = -6; j < 7; j++) {
      float x = s * 7.98f + j * .96f;
      line({x, cy - size * .5f + .8f, -.004},
           {x, cy + size * .5f - .84f, -.004}, .009, welt);
    }
    for (int j = 0; j < 68; j++) {
      float y = cy - size * .5 + .83 + j * (size - 1.7) / 68;
      line({s * 2.14f, y, -.008}, {s * 2.14f, y + .045f, -.008}, .019, sand);
    }
    if (section) {
      box({7.99f * s, .684f, -3.22}, {12.9, .19, 5.22}, welt, .09);
      for (int j = 0; j < 42; j++) {
        float x = 1.81 + (j % 7) * .48f, z = -.93f - (j / 7) * .84f;
        orb({x * s, .559f, z}, {.068, .044, .068}, fabric, 8);
      }
    }
  }
  box({0, 1.15, -6.44}, {28, 15.59, .46}, navy, .121);
  box({0, 8.72, 1.84}, {36, 1.38, 16}, teal, .64);
  for (float s : {-1.f, 1.f}) {
    int st = p.size();
    V o{s * 7.74f, 5.26, 2.72};
    box(o, {6.45, 2.18, 6.37}, s > 0 ? butter : rose, .953);
    box(o - Y * 1.079, {4.89, .08, .38}, ivory, .035);
    rotateSince(st, o, s * .24);
  }
  windowWall(15, teal, ivory);
}
void tool(V o, float open, float blink) {
  // Two thin, padded feet reach around the shell before closing.
  V h = o + Z * 5.29;
  box(h, {2.92, 1.72, 1.97}, coral, .356);
  box(h - Y * .77, {2.52, .35, 1.24}, ink, .164);
  box(h + Z * .92, {2.47, 1.47, .26}, brass, .11);
  cyl(h + Z * 1.28, .64, .68, dark, .084);
  cyl(h + Z * 4.14, .407, 5.34, steel, .04);
  cyl(h + Z * 1.62, .68, .16, amber, .046);
  for (float s : {-1.f, 1.f}) {
    float x = (.682f + .334f * open) * s;
    box(h - Y * .97f + X * (s * .472), {.196, .086, .098f + .37f * (1 - blink)},
        mint, .04);
    V a = o + X * x;
    box(a + Z * 4.05, {.49, 1.25, .66}, dark, .12);
    cyl(a + Z * 4.04 - Y * .648, .149, .046, brass, .021, 32, 0, Y);
    box(a + Z * 1.77, {.124, .52, 4.43}, chrome, .057);
    box(a + Z * .32, {.138, .534, 1.36}, amber, .06);
    beam(a - Z * .414, a - X * (.273 * s) - Z * .55, .143, .55, coral, .058);
    orb(a - X * (s * .257) - Z * .549, {.105, .281, .096}, coral, 16);
  }
}
Camera episode(float frame) {
  bool cover = frame >= 16;
  float t = cover ? 8.38 : frame;
  bool section = t >= 5.42 && t < 9.84;
  couch(section);
  // The open charging case acts as a visual reference for scale and
  // destination.
  V c{5.16, 0, .76};
  box(c - Z * .44, {4.87, 3.64, .64}, ivory, .30);
  for (float s : {-1.f, 1.f}) {
    box(c + Y * (1.51 * s) + Z * .256, {4.87, .61, 1.005}, ivory, .301);
    box(c + X * (2.19 * s) + Z * .256, {.49, 2.84, 1.005}, ivory, .229);
    V seat = c + X * (s * 1.01f) - Y * .265 + Z * .871;
    // Through sockets leave space for the stems inside the case.
    hoop(seat, .533, .143, dark);
    hoop(seat + Z * .073, .46, .034, steel);
    band(seat, .402, .057, .402, -.97, rubber);
    for (int i = 0; i < 64; i++) {
      auto border = [&](int j) {
        int q = j / 8;
        float r = j % 8 * .125f;
        V rim[] = {{1.01, 0, 0},      {1.01, 1.815, 0},  {0, 1.815, 0},
                   {-1.01, 1.815, 0}, {-1.01, 0, 0},     {-1.01, -1.285, 0},
                   {0, -1.285, 0},    {1.01, -1.285, 0}, {1.01, 0, 0}};
        return rim[q] * (1 - r) + rim[q + 1] * r;
      };
      V a = border(i), b = border(i + 1), o = seat - Z * .076;
      quad(o + a, o + b, o + b.norm() * .40, o + a.norm() * .40, navy);
      quad(o + a, o + b, o + b - Z * .195, o + a - Z * .195, navy);
    }
  }
  box(c + V{0, 1.66, 1.96}, {4.86, .94, 3.73}, ivory, .43);
  box(c + V{0, 1.21, 1.91}, {4.32, .17, 3.02}, alloy, .081);
  box(c + V{0, 1.108, 1.91}, {4.15, .14, 2.81}, snow, .069);
  cyl(c - Y * 1.817, .079, .061, t >= 14.1 ? mint : amber, .022, 18, 0, Y);
  earbud({6.17, 0, 2.38}, 0);
  float down = sat((t - .21) / 1.56);
  float fall = 1.33f - 5.89f * down * down;
  float bounce = t < 1.77 ? 0
                          : .37f * fabsf(sinf(13.6f * (t - 1.77f))) *
                                expf(-6 * (t - 1.77f));
  float reach = ease(t, 3.18, 6.95);
  float lift = ease(t, 8.51, 11.22);
  float across = ease(t, 11.27, 12.97);
  float drop = ease(t, 13.0, 14.08);
  float open = 1 - ease(t, 7.23, 8.11) + ease(t, 14.1, 14.54);
  V target{4.15f * across, 0, -4.56f + 8.79f * lift - 1.85f * drop};
  V bud =
      t < 2.45 ? V{-.275f + .275f * ease(t, 0, .72), 0, fall + bounce} : target;
  earbud(bud, -.32f * (1 - ease(t, 0, .78)));
  V toolbase = target + Z * (15 * (1 - reach) + 6.34f * ease(t, 14.55, 15.47));
  tool(toolbase, open, bump(t, 10.52, 10.64, 10.8, 10.98));
  if (cover)
    return {{0, 0, -5.09}, .18, .148, 3.95, 6};
  if (t < 1.98)
    return {{.08, 0, .64f - 3.89f * down * down},
            -.41f + .41f * ease(t, .51, 1.49),
            .55f + .87f * ease(t, .27, 1.77),
            5.02f - .65f * ease(t, 0, 1.76),
            4};
  if (t < 3.83)
    return {{0, 0, -4.41},
            .024,
            1.38f - .16f * ease(t, 1.98, 3.83),
            4.92f - 1.42f * ease(t, 2, 3.83),
            5};
  if (t < 5.42)
    return {{0, 0, 3.36f - 2.58f * ease(t, 3.83, 5.41)},
            .32f - .29f * ease(t, 3.83, 5.42),
            .37,
            7.42f,
            6};
  if (t < 7.2)
    return {{0, 0, -3.52f - .75f * ease(t, 5.42, 7.2)},
            -.106,
            .115,
            4.75f - 1.07f * ease(t, 5.42, 7.2),
            6};
  if (t < 9.84)
    return {{0, 0, target.z - .147f},
            -.24f + .47f * ease(t, 7.2, 9.84),
            .125,
            2.979f + 1.41f * ease(t, 8.25, 9.84),
            6};
  if (t < 11.3)
    return {{0, 0, .21f + 3.03f * ease(t, 9.84, 11.3)}, .38, .234, 6.18, 6};
  if (t < 13.0)
    return {{2.17, 0, 3.61}, .18f - .43f * ease(t, 11.3, 13), .306, 10.8, 5};
  if (t < 14.63)
    return {{4.77, 0, 2.87}, -.42f + .18f * ease(t, 13, 14.63), .371, 5.65, 7};
  return {{5.12, 0, 2.1},
          .31f - .57f * ease(t, 14.63, 16),
          .62,
          6.64f - .69f * ease(t, 14.63, 16),
          7};
}
