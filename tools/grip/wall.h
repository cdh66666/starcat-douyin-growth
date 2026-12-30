// Vertical delivery test. Z is up, the cabin is on the negative Y side.
const bool coordsOnly = getenv("METRICS_ONLY");
Mat leaf{{.03, .8, .23}, 0, 85, 3.6}, pumpkin{{1, .185, .009}, .15, 85},
    shell{{.78, .81, .78}, .27, 76}, copper{{.65, .21, .067}, .78, 100},
    varnish{{.21, .087, .03}, .1, 34}, steelblue{{.093, .149, .19}, .51, 100},
    frost{{.36, .56, .68}, .5, 112}, tungsten{{1, .57, .25}, 0, 40, 2.1},
    skyline{{.075, .081, .109}, .3, 50, -1};
V pads[4], body, join;
void survey(Camera c, V eye, V right, V up, V dir, float dist, float time) {
  if (!getenv("PROJECTIONS"))
    return;
  fprintf(stderr, "@ %i", int(time * 24 + .5));
  auto mark = [&](V v) {
    V q = v - eye;
    float a = 1080 * dist / (q.dot(dir) * c.width);
    fprintf(stderr, " %.1f %.1f", 540 + q.dot(right) * a, 960 - q.dot(up) * a);
  };
  for (auto u : pads)
    mark(u);
  mark(body);
  mark(join);
  mark(pads[0] - Y * .28);
  mark(pads[0] + Z * .2);
  fprintf(stderr, "\n");
}
void disk(V a, float r, float h, Mat m) {
  cyl(a, r, h, m, min(h * .2f, .006f), 48, 0, Y);
}
void rivet(V a) {
  cyl(a, .011, .01, chrome, .0015, 8, 0, Y);
  cyl(a - Y * .005, .005, .003, rubber, 0, 6, .6, Y);
}
void hose(V a, V b, V c, V d, float r, Mat col) {
  V v = a;
  for (int i = 1; i <= 18; i++) {
    float x = i / 18.f, y = 1 - x;
    V w = a * (y * y * y) + b * (3 * y * y * x) + c * (3 * y * x * x) +
          d * (x * x * x);
    line(v, w, r, col);
    v = w;
  }
}
void suction(V u, Mat lamp, float raised) {
  float r = .144 - raised * .019;
  // Flexible lip, pleats and a perforated manifold, open from the wall side.
  for (int k = 0; k < 2; k++) {
    float f = k ? .008 : 0;
    band(u, r - f, 0, r - f - .008, -.022, rubber, 64, 0, Y);
    band(u, r - f - .008, -.022, .091 - f, -.049, dark, 64, 0, Y);
    band(u, .091 - f, -.049, .101 - f, -.061, rubber, 64, 0, Y);
    band(u, .101 - f, -.061, .076 - f, -.076, ink, 64, 0, Y);
  }
  hoop(u - Y * .004, r - .004, .005, ink, Y);
  hoop(u - Y * .021, r - .009, .004, lamp, Y);
  disk(u - Y * .081, .079, .026, alloy);
  disk(u - Y * .065, .052, .014, ink);
  for (int i = 0; i < 9; i++)
    disk(u + turnY(X * .039, tau * i / 9) - Y * .057, .007, .003, rubber);
  disk(u - Y * .053, .016, .011, lamp);
  disk(u - Y * .106, .083, .032, pumpkin);
  disk(u - Y * .131, .068, .046, steel);
  disk(u - Y * .16, .09, .045, ink);
  disk(u - Y * .183, .076, .022, alloy);
  disk(u - Y * .197, .062, .017, lamp);
  disk(u - Y * .209, .044, .015, ink);
  for (int i = 0; i < 3; i++)
    rivet(u - Y * .219 + turnY(X * .024, tau * i / 3));
}
void leg(V v, V w, float side) {
  V d = w - v;
  line(v, w, .036, chrome);
  line(v, v + d * .58, .053, ink);
  line(v + d * .074, v + d * .48, .055, shell);
  line(v + d * .46, v + d * .515, .056, pumpkin);
  line(v + d * .76, w, .046, dark);
  orb(v, {.073, .074, .073}, alloy, 20);
  hose(v - Y * .041, v + X * (.08 * side) - Y * .167,
       w + X * (.04 * side) - Y * .156, w - Y * .013, .013, rubber);
  hose(v, v + X * (.13 * side) - Y * .11, w + X * (.10 * side) - Y * .092, w,
       .007, copper);
}
void pod(V a, float t, bool alarm) {
  box(a, {.506, .214, .764}, ink, .064);
  box(a + Y * .113, {.408, .027, .684}, dark, .013);
  for (int i = -6; i <= 6; i++)
    box(a + Y * .133 + Z * (.024 * i - .062), {.295, .013, .013}, ink, .003);
  for (int k : {-1, 1})
    box(a + Y * .133 + Z * .197 + X * (.037 * k), {.057, .015, .116}, pumpkin,
        .006);
  box(a + Y * .133 - Z * .263, {.21, .015, .017}, mint, .005);
  box(a - Y * .036, {.496, .188, .736}, shell, .051);
  for (int k : {-1, 1}) {
    box(a + X * (k * .237), {.075, .18, .52}, dark, .029);
    for (int i = -2; i <= 2; i++)
      box(a + X * (k * .273) + Z * (i * .047), {.014, .126, .018}, steel, .005);
    box(a + X * (k * .221) - Y * .127, {.03, .032, .469}, pumpkin, .008);
  }
  V h = a + V{0, -.113, .34};
  box(h, {.405, .216, .204}, pumpkin, .052);
  box(h - Y * .071, {.39, .146, .146}, ink, .047);
  box(h - Y * .128, {.346, .049, .109}, glass, .022);
  for (int k : {-1, 1}) {
    V c = h + X * (k * .125) - Y * .153;
    disk(c, .038, .018, steel);
    disk(c - Y * .01, .029, .02, glass);
    disk(c - Y * .021, .016, .006, teal);
    disk(c - Y * .025, .009, .006, blue);
    disk(c - Y * .029 + X * .007 + Z * .007, .004, .001, ice);
  }
  for (int i = -3; i <= 3; i++)
    box(h + X * (i * .018) - Y * .157,
        {.008, .006, .037f + .01f * cosf(10 * t + i)}, alarm ? red : mint);
  // Sealed thermal takeout carrier. Bail handle, silicone band and steam
  // emblem.
  V q = a + V{0, -.33, -.077};
  box(q - Z * .233 + Y * .08, {.481, .597, .07}, dark, .025);
  box(q - Z * .235 - Y * .22, {.421, .018, .021}, alarm ? red : tungsten, .005);
  cyl(q - Z * .182, .217, .06, ink, .012);
  band(q, .184, -.165, .209, .171, pumpkin);
  cyl(q + Z * .168, .22, .055, ivory, .014);
  cyl(q + Z * .203, .215, .03, dark, .007);
  cyl(q + Z * .222, .207, .023, pumpkin, .007);
  for (int k : {-1, 1}) {
    V u = q + X * (k * .206) + Z * .099;
    box(u + Z * .084, {.023, .069, .19}, ink, .011);
    cyl(u, .039, .04, steel, .006, 32, 0, X);
    cyl(u + X * (k * .018), .022, .01, rubber, .002, 24, 0, X);
  }
  box(q + Z * .274, {.434, .07, .029}, ink, .013);
  for (int i = 0; i < 4; i++)
    hoop(q - Z * (.145 - i * .011), .187 + .0008 * i, .004, amber);
  V g = q - Y * .201;
  disk(g, .112, .024, ink);
  disk(g - Y * .011, .102, .014, pumpkin);
  g = g - Y * .02;
  for (int k = 0; k < 12; k++)
    box(g - Z * (.005 + .004 * k), {.156f - .001f * k * k * .65f, .006, .0045},
        ivory);
  for (int k = -1; k <= 1; k++)
    hose(g + X * (k * .037) + Z * .015, g + X * (k * .037 - .033) + Z * .044,
         g + X * (k * .037 + .028) + Z * .044, g + X * (k * .037) + Z * .079,
         .006, ivory);
  // Machined Starcat chevron.
  V m = h + Z * .086 - Y * .102;
  for (float k : {-1.f, 1.f}) {
    V e = m + X * (.038 * k);
    quad(e + Z * .016, e - Z * .014, m - Z * .021, m + Z * .002, ink);
  }
}
void facade(float scroll, float t, bool interior) {
  // Open optical plane at y=0. Metal edges and the interior establish the glass
  // plane.
  for (int k = -3; k <= 3; k++) {
    float x = k * 1.72f + .86f;
    box({x, .065, 0}, {.087, .137, 23}, steelblue);
    box({x, -.009, 0}, {.056, .017, 23}, alloy);
    box({x - .029f, -.016, 0}, {.004, .005, 23}, frost);
    for (int j = -4; j <= 4; j++) {
      float z = j * 1.5f - fmodf(scroll, 1.5f);
      box({x, -.024, z}, {.043, .009, .33}, ink);
      box({x, -.03, z}, {.014, .003, .205}, j % 3 == 0 ? sunset : ice);
      for (int l : {-1, 1})
        rivet({x, -.03f, z + l * .14f});
    }
  }
  float offset = fmodf(scroll, 3.3f);
  for (int j = -4; j <= 4; j++) {
    float z = j * 3.3f - 1.11f - offset;
    if (t >= 18.5 && t < 26.8 && j == 1)
      continue;
    box({0, 4.29, z}, {28, 8.39, .295}, steelblue);
    box({0, .115, z}, {26, .21, .146}, ink);
    box({0, .01, z + .073f}, {26, .023, .011}, steel);
    box({0, .033, z - .079f}, {26, .014, .01}, steel);
    for (int k = -3; k <= 3; k++) {
      float x = k * 3.44;
      if (interior && k >= -1 && k <= 0)
        continue;
      box({x, 1.4f, z - .183f}, {2.5, .17, .044}, j % 2 ? tungsten : ice);
      box({x, 3.5f, z + 1.55f}, {.47, .43, 3.22}, dark);
      box({x, 3.22f, z + 1.69f}, {.059, .08, 2.4}, j % 2 ? ice : tungsten);
      box({x + 1.62f, 2.54f, z + .902f}, {2.69, .89, .089}, varnish);
      for (int l : {-1, 1}) {
        box({x + 1.62f + l * .91f, 2.56f, z + .48f}, {.085, .77, .82},
            steelblue);
        box({x + 1.62f + l * .52f, 2.47f, z + 1.174f}, {.039, .053, .42},
            steel);
        box({x + 1.62f + l * .52f, 2.4f, z + 1.31f}, {.778, .063, .437}, ink);
        box({x + 1.62f + l * .52f, 2.36f, z + 1.31f}, {.74, .022, .397}, teal);
      }
    }
  }
  for (int i = -13; i <= 13; i++) {
    float x = i * 3.88;
    box({x, 6.8, 0}, {.123, 1, 46}, steelblue);
    box({x, 7, 0}, {3.8, .43, 46}, skyline);
    // Offset street canyon, viewed from the far side of the pane.
    float high = hash32(519 + i) % 23 - 11.f;
    box({x * 2, -26.f - (i % 5) * 2, high - 37.f}, {7.42, 5.8, 74}, skyline);
    box({x * 2, -26.f - (i % 5) * 2, high}, {7.43, 5.9, .2}, steelblue);
  }
  for (int k : {-1, 1})
    for (int j = 0; j < 15; j++)
      box({k * (10.f + j % 3), j * 5.f - 47, 0}, {3, 4.9, 88}, skyline);
  if (interior) {
    // Interior reveal, a shut entrance door at right and a table lamp at left.
    V c{-1.53, .262, -.001};
    box(c, {1.52, .21, 3.08}, shell);
    box(c + Y * .11, {1.153, .11, 2.24}, ink, .011);
    box(c + Y * .172, {1.058, .04, 2.17}, varnish, .009);
    for (int i = 0; i < 15; i++)
      box(c + V{-.49f + .07f * i, .198, 0}, {.003, .008, 2.15}, ink);
    V u = c + V{-.38, .221, -.093};
    box(u, {.079, .057, .31}, dark, .01);
    line(u, u + Y * .106, .026, brass);
    line(u + Y * .106, u + Y * .106 + X * .185, .023, brass);
    box(c + V{0, .208, .399}, {.19, .033, .075}, brass, .01);
    V h{1.12, .67, -.36};
    box(h, {.91, .71, .087}, varnish, .024);
    for (int k : {-1, 1})
      box(h + X * (k * .34) - Z * .36, {.054, .51, .68}, ink);
    cyl(h + Z * .067, .146, .05, brass, .009);
    cyl(h + Z * .24, .015, .35, steel);
    band(h, .258, .381, .151, .64, tungsten);
    for (int i = 0; i < 29; i++)
      box({0, 3.78f - .13f * i, -.944}, {5, .127, .027}, varnish);
  }
}
Camera episode(float t) {
  sun = V{-.52, -.82, .39}.norm();
  hazeColor = {.31, .419, .50};
  focal = 1.35;
  bool cover = t >= 48, wet = t >= 18.5 && t < 26.8, seam = t >= 30 && t < 41;
  float walk = t < 4      ? t * 1.61f
               : t < 6.6  ? (t - 4) * .94f
               : t < 9.25 ? (t - 6.6f) * .832f
               : t < 12   ? min(.25f, (t - 9.25f) * .225f)
               : t < 26.8 ? 0
               : t < 30   ? (t - 26.8f) * 2.5f
               : t < 41   ? 0
                          : min(.75f, (t - 41) * .52f);
  if (cover)
    walk = .246;
  float slip = 1.493f * sq(sat((t - 23.64f) / 1.61f)) -
               .069f * bump(t, 25.25, 25.34, 25.34, 25.57);
  float scroll = wet ? .64f : seam ? .28f : t >= 41 ? 0 : walk * .28f;
  float drift = wet ? .62f - slip : 0;
  if (t >= 26.8 && t < 30)
    scroll += 5.3f * ease(t, 27.47, 29.94);
  body = {0, -.177f - .011f * sin(8 * pi * walk), drift};
  join = {.475, 0, .532};
  bool leak = seam && t >= 31 && t < 39.62;
  for (int i = 0; i < 4; i++) {
    float side = (i == 0 || i == 3) ? 1 : -1, upper = i % 2 ? -1 : 1;
    float u = walk - .25f * i, f = u - floorf(u), s = ease(f, .02, .23),
          lift = bump(f, 0, .074, .166, .242);
    float rel = (s - f - .38f) * .28f;
    if (wet || seam || t >= 12 && t < 26.8)
      rel = 0;
    if (seam && i == 0) {
      rel = .211 * ease(t, 30.04, 30.98) + .229 * ease(t, 38.03, 39.56);
      lift = bump(t, 30, 30.21, 30.74, 31) + bump(t, 38, 38.37, 39.17, 39.61) +
             .146 * bump(t, 31.04, 31.38, 37.92, 38.04);
    }
    V v = {side * .475f, -.084f * lift, drift + upper * .321f + rel};
    pads[i] = v;
    if (!coordsOnly) {
      leg(body + V{side * .201f, .012f, upper * .227f}, v - Y * .156, side);
      suction(v, leak && i == 0 ? red : lift > .04 ? sunset : leaf, lift);
    }
  }
  if (!coordsOnly) {
    facade(scroll, t, t >= 43.5 && !cover);
    pod(body, t, leak || wet && t > 23.65);
    if (seam) {
      box({0, .008, .532}, {1.706, .022, .048}, rubber);
      for (float k : {-1.f, 1.f})
        box({0, .003f, .532f + k * .027f}, {1.703, .009, .008}, steel);
    }
    if (wet) {
      // Thin amber trails are enlarged to make the oil film visible.
      Mat oil{{.64, .31, .058}, .61, 148, .153};
      for (int k : {-1, 1}) {
        V outlet{k * .47f, .012f, 1.317f};
        box(outlet, {.43, .057, .093}, steel, .012);
        box(outlet + Y * .03, {.316, .012, .039}, amber, .004);
        box(outlet + Z * .123, {.21, .042, .19}, dark, .011);
        for (int i = 0; i < 41; i++) {
          float speed = .32f + .69f * float(hash32(i) % 100) / 100;
          float z =
              1.26f - speed * min(3.12f, max(.002f, t - 18.5f - .006f * i));
          float x = k * .47f + .0036f * (int(hash32(43 + i) % 100) - 50);
          float w = .0026f + .000158f * (hash32(i + 71) % 100);
          float track = (1.26f - z);
          auto flow = [&](float u) {
            return V{x + .012f * sinf(15 * u + i) + .007f * sinf(22 * u - i),
                     .001, 1.26f - u};
          };
          V head = flow(track);
          orb(head, {w, w, w * 1.84f}, oil, 12);
          if (i % 4 == 0) {
            float r = w * .46;
            for (int j = 0; j < 42; j++) {
              float l = track * j / 42, rgt = track * (j + 1) / 42;
              line(flow(l), flow(rgt), r * (.85 + .22 * cos(23 * l + i)), oil);
            }
          }
        }
      }
      box({0, -.264, -1.299}, {1.451, .616, .141}, ink, .023);
      for (int k = -6; k <= 6; k++)
        box({k * .102f, -.572f, -1.3}, {.056, .009, .101}, butter);
    }
  }
  auto cam = [&](V o, float a, float e, float w, float b = 1.76f) {
    return Camera{o, a, e, w, b};
  };
  V center = body - Y * .099, foot = pads[0] - Y * .083;
  if (cover)
    return cam(center - Z * .045, .48, .39, 1.68, 2);
  if (t < 2.11)
    return cam(center, .61f - .83f * ease(t, 0, 2.2),
               .4f - .59f * ease(t, 0, 2.12), 1.49 + .10 * ease(t, 0, 2.11));
  if (t < 4) {
    focal = .88;
    return cam(center + Z * (1.12 * ease(t, 2.11, 4)), -.62,
               -.57 - .55 * ease(t, 2.11, 4), 1.65 + 3.17 * ease(t, 2.11, 4));
  }
  if (t < 6.6)
    return cam(body - Y * .427 + Z * (.18 * ease(t, 4, 6.6)),
               .38 - .75 * ease(t, 4, 6.6), .27, .51 + .591 * ease(t, 4, 6.6),
               3);
  if (t < 9.25)
    return cam(center, 3.66 - .94 * ease(t, 6.6, 9.25), .12,
               1.65 - .21 * ease(t, 6.6, 9.25), 1.75);
  if (t < 12)
    return cam(foot + Y * .06, 3.65 - .75 * ease(t, 9.25, 12), .18,
               .54 - .176 * ease(t, 9.25, 12), 2.5);
  if (t < 15)
    return cam(foot, 1.08 + .36 * ease(t, 12, 15), .16 - .28 * ease(t, 12, 15),
               .665 - .18 * ease(t, 12, 15), 2.5);
  if (t < 18.5)
    return cam(center, .87 - .561 * ease(t, 15, 18.5),
               -.19 + .32 * ease(t, 15, 18.5), 1.59 + .22 * ease(t, 15, 18.5));
  if (t < 21)
    return cam(foot + Z * (.398 - .435 * ease(t, 18.5, 21)),
               2.84 + .22 * ease(t, 18.5, 21), .051,
               .421 + .223 * ease(t, 18.5, 21));
  if (t < 24)
    return cam(center, -.489 + .499 * ease(t, 21, 24),
               .31 - .31 * ease(t, 21, 24), 1.433 + .137 * ease(t, 21, 24));
  if (t < 26.8)
    return cam({0, -.267f, -.17f - .44f * ease(t, 24.24, 25.75)},
               .153 + .38 * ease(t, 24, 26.8), .018,
               1.774 - .35 * ease(t, 25.26, 26.8));
  if (t < 28.45)
    return cam(center, 1.07 - .72 * ease(t, 26.8, 28.45), .57,
               1.54 + .5 * ease(t, 26.8, 28.45));
  if (t < 30)
    return cam(center, -.57, -.84 + .72 * ease(t, 28.45, 30),
               2.79 - 1.16 * ease(t, 28.45, 30));
  if (t < 32.5)
    return cam(foot, .242 + .6 * ease(t, 30, 32.5), .16,
               .827 - .37 * ease(t, 30, 32.5), 2.6);
  if (t < 35.5)
    return cam(join, 3.69 - .71 * ease(t, 32.5, 35.5), -.15,
               .514 - .114 * ease(t, 32.5, 35.5));
  if (t < 38)
    return cam(center + Z * .08, .13 - .458 * ease(t, 35.5, 38), .32,
               1.636 - .199 * ease(t, 35.5, 38));
  if (t < 41)
    return cam(foot - Z * .057, .867 - .691 * ease(t, 38, 41), .14,
               .706 + .252 * ease(t, 38, 41));
  if (t < 43.5)
    return cam(center, -.77 + .87 * ease(t, 41, 43.5),
               -.14 + .36 * ease(t, 41, 43.5), 1.85 - .51 * ease(t, 41, 43.5));
  if (t < 45.5)
    return cam(body - Y * .247 + Z * .336, .375 - .411 * ease(t, 43.5, 45.5),
               .059, .82 - .383 * ease(t, 43.5, 45.5));
  focal = 1.02;
  return cam({-.54f, .048, 0}, 3.07 + .17 * ease(t, 45.5, 48), .084,
             2.78 + 1.089 * ease(t, 45.5, 47.5));
}
