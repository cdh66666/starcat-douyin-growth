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
    V h{7.98f * s, cy, -4.36};
    box(h, {13.61, size, 8.72}, fabric, .84);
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
      box({7.99f * s, .684f, -4.39}, {12.9, .19, 7.52}, welt, .09);
      for (int j = 0; j < 63; j++) {
        float x = 1.81 + (j % 7) * .48f, z = -.93f - (j / 7) * .84f;
        orb({x * s, .559f, z}, {.068, .044, .068}, fabric, 8);
      }
    }
  }
  box({0, 1.15, -8.92}, {28, 15.59, .46}, navy, .121);
  box({0, 8.72, 1.54}, {36, 2.36, 20}, teal, .64);
  for (float s : {-1.f, 1.f}) {
    int st = p.size();
    V o{s * 7.74f, 5.26, 2.72};
    box(o, {6.45, 2.18, 6.37}, s > 0 ? butter : rose, .953);
    box(o - Y * 1.079, {4.89, .08, .38}, ivory, .035);
    rotateSince(st, o, s * .24);
  }
  // Upholstered arms and feet visible in the opening wide shot.
  for (float sign : {-1.f, 1.f}) {
    box({sign * 16.84f, .97f, -2.55f}, {4.19, 16.1, 12.97}, teal, 1.27);
    cyl({sign * 12.f, -5.f, -9.48f}, .80, 1, wood, .13);
  }
  floorboards(-10.02, wood);
  windowWall(15, teal, ivory);
}
void tool(V o, float open, float blink) {
  // Two thin, padded feet reach around the shell before closing.
  V h = o + Z * 7.85;
  box(h, {2.92, 1.72, 1.97}, coral, .356);
  box(h - Y * .77, {2.52, .35, 1.24}, ink, .164);
  box(h + Z * .92, {2.47, 1.47, .26}, brass, .11);
  cyl(h + Z * 1.28, .64, .68, dark, .084);
  cyl(h + Z * 4.14, .407, 5.34, steel, .04);
  cyl(h + Z * 1.62, .68, .16, amber, .046);
  for (float s : {-1.f, 1.f}) {
    float x = (.705f + .306f * open) * s;
    box(h - Y * .97f + X * (s * .472), {.196, .086, .098f + .37f * (1 - blink)},
        mint, .04);
    V a = o + X * x;
    box(a + Z * 6.61, {.49, 1.25, .66}, dark, .12);
    cyl(a + Z * 6.60 - Y * .648, .149, .046, brass, .021, 32, 0, Y);
    box(a + Z * 3.05, {.124, .52, 6.99}, chrome, .057);
    box(a + Z * .32, {.138, .534, 1.36}, amber, .06);
    beam(a - Z * .414, a - X * (.273 * s) - Z * .55, .143, .55, coral, .058);
    orb(a - X * (s * .257) - Z * .545, {.100, .26, .096}, coral, 16);
  }
}
Camera episode(float frame) {
  bool cover = frame >= 16;
  float t = cover ? 8.16 : frame;
  bool section = (t >= 1.66 && t < 3.8) || (t >= 5.08 && t < 10.46);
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
  float down = sat((t - .12f) / 1.20f);
  float fall = 2.41f - 9.45f * down * down;
  float bounce = t < 1.32 ? 0
                          : .37f * fabsf(sinf(13.6f * (t - 1.32f))) *
                                expf(-6 * (t - 1.32f));
  float reach = ease(t, 3.88, 6.93);
  float lift = ease(t, 8.36, 11.31);
  float across = ease(t, 11.31, 12.91);
  float drop = ease(t, 13.0, 14.08);
  float open = 1 - ease(t, 7.08, 8.08) + ease(t, 14.1, 14.54);
  V target{4.15f * across, 0, -7.04f + 11.27f * lift - 1.85f * drop};
  V bud =
      t < 2.45 ? V{-.71f + .71f * ease(t, 0, .77), 0, fall + bounce} : target;
  earbud(bud, -.49f * (1 - ease(t, 0, .68)));
  V toolbase = target + Z * (18 * (1 - reach) + 6.34f * ease(t, 14.55, 15.47));
  if (t >= 3.8)
    tool(toolbase, open, bump(t, 10.52, 10.64, 10.8, 10.98));
  if (t >= 1.66 && t < 3.8) {
    float q = bump(t, 1.63, 2.36, 3.02, 3.79);
    float tryAgain = .30f * bump(t, 2.48, 2.67, 2.68, 2.99);
    pointHand({-.17f + .118f * q, .05f, 5.82f - 9.49f * q + tryAgain}, 2.05f,
              -.024f, rose);
  }
  if (cover)
    return {{0, 0, -7.52}, -.20, .135, 3.75, 6};
  if (t < 1.66) {
    float r = ease(t, .08, 1.22), w = ease(t, 0, .91);
    return {{.7f * (1 - r), 0, .85f - 7.61f * down * down},
            -.32f * (1 - r),
            .54f + .92f * r,
            24.19f - 18.80f * w,
            4};
  }
  if (t < 3.80)
    return {{0, 0, -2.59f - 1.46f * ease(t, 1.66, 2.85)},
            -.12f + .27f * ease(t, 1.66, 3.8),
            .084f,
            10.32f - 3.37f * ease(t, 1.68, 2.77),
            5};
  if (t < 5.08)
    return {{0, 0, 3.94f - 2.12f * ease(t, 3.80, 5.08)}, .28f, .41, 9.87f, 6};
  if (t < 7.05)
    return {{0, 0, -3.11f - 3.52f * ease(t, 5.08, 6.98)},
            -.28f + .32f * ease(t, 5.08, 6.98),
            .045,
            8.13f - 4.69f * ease(t, 5.08, 6.98),
            5};
  if (t < 8.65)
    return {{0, -.15, target.z - .22f},
            .042f - .114f * ease(t, 7.05, 8.65),
            .03,
            2.91f - .31f * ease(t, 7.05, 8.65),
            5};
  if (t < 10.46)
    return {{0, 0, target.z - .28f},
            -.07f + .145f * ease(t, 8.65, 10.46),
            .053,
            2.72f + 2.36f * ease(t, 8.65, 10.46),
            6};
  if (t < 11.31)
    return {{0, 0, target.z - .39f},
            .194,
            .323,
            5.5f + .86f * ease(t, 10.46, 11.31),
            5};
  if (t < 13.0)
    return {{2.77f, 0, 3.58}, .19f - .45f * ease(t, 11.31, 13), .34, 10.72, 6};
  if (t < 14.63)
    return {{4.77, 0, 2.87}, -.294f + .26f * ease(t, 13, 14.63), .44, 5.64, 7};
  return {{5.12, 0, 2.42},
          .12f - .44f * ease(t, 14.63, 16),
          .68,
          6.27f - .88f * ease(t, 14.63, 16),
          6};
}
