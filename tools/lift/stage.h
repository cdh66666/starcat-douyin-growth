// East bank service yard. Keep the v2 shot callable without overriding the
// renderer.
#define episode city02
#define survey city02Survey
#include "../city/city.h"
#undef survey
#undef episode
Mat paint{{1, .38, .012}, .17, 72}, crates{{.85, .043, .009}, .17, 49},
    bluesteel{{.058, .26, .361}, .54, 83},
    copperwire{{.72, .204, .028}, .74, 145},
    amberLED{{1, .377, .008}, 0, 44, 3.8}, seaLED{{.016, .95, .59}, 0, 56, 3.9};
V car, weight, drive, corner;
void survey(Camera cam, V eye, V right, V up, V dir, float dist, float time) {
  if (!getenv("PROJECTIONS"))
    return;
  fprintf(stderr, "@ %i", int(time * 24 + .5));
  for (V v : {car, weight, drive, car + Z * 1.9, weight + Z * 1.42, corner, W20,
              truck + tool, L01 + Z * 2.68, car - Z * .26, car + X * .93,
              weight + X * .67}) {
    V q = v - eye;
    float factor = 1080 * dist / (cam.width * q.dot(dir));
    fprintf(stderr, " %.1f %.1f", 540 + q.dot(right) * factor,
            960 - q.dot(up) * factor);
  }
  fprintf(stderr, "\n");
}
void faceDisc(V p, float r, float len, Mat m) {
  cyl(p, r, len, m, min(.02f, len * .2f), 64, 0, Y);
}
void bolt(V o, float r = .03f) {
  cyl(o, r, r * .62, steel, .003, 6, .2, Y);
  cyl(o - Y * (r * .34), .48 * r, .007, ink, 0, 6, .27, Y);
}
#include "hardware.h"
void boxLoad(V u) {
  stencil(u + V{.127, -.345, .164}, .168);
  box(u, {.715, .68, .574}, crates, .052);
  for (float k : {-1.f, 1.f}) {
    box(u + Z * (k * .259), {.745, .705, .073}, ink, .017);
    box(u + Z * (k * .256), {.751, .709, .029}, steel, .006);
    box(u + X * (k * .293), {.066, .723, .553}, dark, .01);
    box(u + X * (k * .293) - Y * .366 + Z * .17, {.074, .035, .105}, steel,
        .007);
    bolt(u + X * (k * .293) - Y * .384 + Z * .17, .017);
    for (int j = -1; j <= 1; j++)
      box(u + X * (k * .36) + Y * (j * .089), {.03, .045, .36}, amber);
  }
  box(u - Y * .349, {.379, .036, .17}, ink, .016);
  quay::insignia(u - Y * .374, .183);
  for (int k = -2; k <= 2; k++)
    box(u - Y * .344 - Z * .154 + X * (k * .075), {.041, .01, .032}, ivory);
}
void cage(V o, float t, int count, Mat status) {
  // A cutaway car. Four count markers are mass units of the empty car.
  box(o - Z * .139, {1.885, 1.5, .268}, dark, .038);
  box(o - Z * .023, {1.916, 1.53, .051}, steel, .01);
  box(o + V{0, .68, .882}, {1.729, .115, 1.826}, bluesteel, .025);
  for (int k = -5; k <= 5; k++)
    box(o + V{k * .131f, .611, .844}, {.054, .041, 1.54}, ink, .01);
  for (float s : {-1.f, 1.f}) {
    for (float j : {-1.f, 1.f}) {
      V g = o + V{s * .846f, j * .662f, .866};
      box(g, {.112, .16, 1.82}, paint, .014);
      box(g - X * (s * .058), {.019, .137, 1.68}, steel);
      for (float h : {-.702f, .718f})
        bolt(g + Z * h - Y * .081);
    }
    box(o + V{.895f * s, 0, .063}, {.075, 1.349, .126}, alloy, .014);
    for (int j : {0, 1}) {
      V f = o + V{.947f * s, .212f, j * 1.715f};
      box(f, {.13, .322, .36}, ink, .017);
      faceDisc(f - Y * .169, .081, .069, steel);
      bolt(f - Y * .205);
    }
  }
  box(o + Z * 1.756, {1.921, 1.509, .185}, paint, .038);
  box(o + Z * 1.894, {.75, .632, .146}, alloy, .037);
  box(o + V{0, -.748, 1.753}, {1.58, .045, .108}, ink, .018);
  box(o + V{0, -.779, 1.757}, {1.377, .022, .05}, status, .009);
  box(o + V{0, -.129, 1.654}, {1.591, .507, .051}, ice);
  for (int k = 0; k < 4; k++) {
    V r = o + V{-.647f + k * .432f, -.772, -.147};
    box(r, {.378, .068, .155}, paint, .016);
    box(r - Y * .038, {.31, .022, .065}, amberLED, .007);
  }
  trimCar(o);
  if ((t >= 19.75 && t < 22.76) || (t >= 27.5 && t < 30))
    feeder(o, t);
  for (int i = 0; i < count; i++) {
    float s = i % 2 ? 1 : -1;
    float a = i < 2 ? 19.84f : 27.567f;
    if (t < 5 || t > 30.01)
      a = -5;
    float phase = ease(t, a + (i % 2) * .54, a + .855 + (i % 2) * .54);
    V q = o +
          V{s * .387f, -.096f - 1.981f * (1 - phase), .299f + .604f * (i / 2)};
    boxLoad(q);
  }
}
void blocks(V o) {
  for (int j = 0; j < 6; j++) {
    V u = o + Z * (.247 * j);
    box(u, {1.358, .76, .232}, bluesteel, .026);
    box(u - Y * .386, {1.175, .039, .163}, teal, .011);
    for (int k : {-1, 1}) {
      box(u + V{.667f * k, -.343, 0}, {.092, .155, .219}, steel, .012);
      bolt(u + V{.667f * k, -.428, 0}, .032);
    }
    box(u - Y * .409, {.735, .018, .072}, mint, .005);
    for (int s : {-1, 1})
      bolt(u + V{s * .496f, -.412, 0}, .039);
  }
  for (int s : {-1, 1}) {
    box(o + V{s * .718f, 0, .61}, {.104, .55, 1.83}, alloy, .023);
    for (int j : {0, 1})
      box(o + V{0, 0, -.18f + 1.611f * j}, {1.59, .87, .133}, steel, .021);
  }
  box(o + Z * 1.578, {.738, .55, .18}, ink, .03);
}
void sheave(float travel, Mat status) {
  V o = drive;
  faceDisc(o + Y * .604, .687, 1.04, alloy);
  for (int j = 0; j < 11; j++)
    faceDisc(o + Y * (.313 + j * .071), .738, .041, dark);
  faceDisc(o, 1.075, .371, dark);
  for (int j : {-1, 1})
    faceDisc(o + Y * (.184 * j), 1.147, .066, steel);
  faceDisc(o - Y * .21, 1.039, .051, ink);
  hoop(o - Y * .242, .932, .031, paint, Y);
  int first = p.size();
  for (int i = 0; i < 8; i++) {
    V v = turnY(Z, tau * i / 8);
    V b = o + v * .71 - Y * .265;
    faceDisc(b, .19, .07, alloy);
    faceDisc(b - Y * .04, .146, .021, rubber);
    bolt(o + v * 1.069 - Y * .218);
    box(o + v * .469 - Y * .25, {.108, .04, .11}, i == 0 ? ice : paint, .012);
  }
  faceDisc(o - Y * .312, .347, .179, paint);
  faceDisc(o - Y * .412, .264, .059, ink);
  faceDisc(o - Y * .458, .138, .083, steel);
  for (int i : {-1, 1})
    bolt(o - Y * .476 + X * (.21 * i), .05);
  rotateSince(first, o, travel / 1.1f);
  hoop(o - Y * .457, .168, .025, status, Y);
  for (int j : {-1, 0, 1}) {
    V a = o + Y * (j * .099);
    for (int k = 0; k < 48; k++)
      line(a + turnY(X * 1.1, -pi * k / 48),
           a + turnY(X * 1.1, -pi * (k + 1) / 48), .03, alloy);
    line(a - X * 1.1, car + Y * (j * .099) + Z * 1.943, .028, chrome);
    line(a + X * 1.1, weight + Y * (j * .099) + Z * 1.607, .028, chrome);
  }
}
void hall() {
  // Roof truss, guide columns, service mezzanines. Open at the camera.
  box({0, 2.67, 4}, {24, .2, 36}, quay::sea);
  for (int l = -6; l <= 6; l++) {
    float x = l * .721f;
    box({x, 2.41, 4}, {.616, .148, 29}, l % 3 ? dark : ink);
    box({x + .327f, 2.17, 4}, {.068, .417, 28}, alloy);
    if (abs(l) == 4)
      box({x, 2.298, 4}, {.137, .055, 28}, ice);
  }
  for (int i = -4; i < 6; i++) {
    float z = 2.6 * i - .5;
    box({0, 1.93f, z}, {19, .284, .217}, ink);
    for (int k : {-1, 1}) {
      V c{3.857f * k, 0, z};
      box(c, {2.73, 3.23, .21}, alloy);
      box(c + V{0, -1.631, .021}, {2.68, .037, .104}, paint);
      line(c + V{-1.28, -1.58, .96}, c + V{1.28, -1.58, .96}, .038, steel);
      for (int j = -2; j <= 2; j++)
        line(c + V{.61f * j, -1.57f, 0}, c + V{.61f * j, -1.57f, .965f}, .028,
             steel);
    }
  }
  for (int k : {-1, 1}) {
    for (float x : {2.102f, .071f}) {
      box({k * x, .28, 4.11}, {.092, .173, 9.7}, steel);
      box({k * x, .161, 4.11}, {.083, .044, 9.68}, dark);
    }
    box({k * 2.302f, .69, 4.11}, {.267, .612, 9.7}, ink);
    for (int i = 0; i < 32; i++) {
      V s{k * 2.296f, .362f, i * .276f};
      box(s, {.217, .047, .116}, i % 4 ? alloy : paint);
    }
    for (int i = 0; i < 4; i++)
      line({k * (2.82f + i * .115f), 1.366, -8},
           {k * (2.82f + i * .115f), 1.366, 15}, .049,
           i % 2 ? copperwire : steel);
  }
  box({0, 0, -.322}, {19, 7, .41}, dark);
  box({0, 0, 9.37}, {18, 3, .29}, dark);
  box({0, 1.37, 7.49}, {3.94, .744, 1.56}, bluesteel);
}
#include "site.h"
float glide(float s) {
  // Short acceleration ramps and a central constant speed interval.
  s = sat(s);
  constexpr float k = .15;
  return (s < k       ? .5f * s * s / k
          : s > 1 - k ? 1 - k - .5f * sq(1 - s) / k
                      : s - .5f * k) /
         (1 - k);
}
Camera episode(float t) {
  bool cover = t >= 48;
  bool street =
      (t >= 5 && t < 8.25) || (t >= 35.52 && t < 39) || (t >= 42.28 && !cover);
  sun = V{-.54, -.68, .55}.norm();
  hazeColor = {.17, .23, .32};
  focal = 1.44;
  timeOfShot = t;
  outside = street;
  carBase = stackBase = 0;
  corner = W20 + V{0, -.756, .69};
  truck = endRover;
  auto cam = [](V f, float a, float e, float w, float b = 1.69) {
    return Camera{f, a, e, w, b};
  };
  if (street) {
    if (!coordsOnly)
      neighborhood(t);
    if (t < 6.61) {
      float u = ease(t, 5, 6.61);
      return cam(endRover + V{.18f + .27f * u, .37f, 1.15f}, .54f - .57f * u,
                 .177f, 2.413f + 1.25f * u);
    }
    if (t < 8.25) {
      float u = ease(t, 6.61, 8.25);
      return cam(L01 + V{0, -.18f, 2.66f - 1.01f * u}, -.66f + .3f * u, .08,
                 1.81 + 4.45 * u);
    }
    if (t < 37.56) {
      float u = ease(t, 35.52, 37.56);
      return cam(L01 + V{3.11f + 8.794f * u, -.55f, .412f}, .94f + .19f * u,
                 .298f, 2.67f + 1.955f * u);
    }
    if (t < 39) {
      float u = ease(t, 37.56, 39);
      return cam(L01 + V{5.9f, -1, 1.04f + 2.95f * u}, -.67f + .31f * u, .46f,
                 11.68f + 6.28f * u);
    }
    if (t < 43.63) {
      float u = ease(t, 42.28, 43.63);
      focal = .91;
      return cam(T01 + V{-3.5, 0, 19.0f + 36.9f * u}, -.75 + .42 * u, -.626f,
                 31.5f - 19.4f * u);
    }
    if (t < 45.24) {
      float u = ease(t, 43.63, 45.24);
      return cam(W20 + V{0, -.326, .18}, -.664 + .95 * u, .26 - .23 * u,
                 2.35 - .746 * u);
    }
    float u = ease(t, 45.24, 48);
    return cam(W20 + V{.108f + .36f * u, -.298f, .27f + .14f * u},
               .38 + .946 * u, .016 - .113 * u, 1.626 - .275 * u, 2.2);
  }
  float f = t < 2.76    ? glide((t + .207) / 2.891)
            : t < 5     ? glide((t - 2.76) / 2.18)
            : t < 14    ? 0
            : t < 19.75 ? glide((t - 14) / 5.62)
            : t < 27.5  ? glide((t - 23.17) / 4.24)
            : t < 39    ? glide((t - 30) / 5.51)
                        : 1 - glide((t - 39) / 3.19);
  if (cover)
    f = .513;
  int count = t < 2.76 ? 0 : t < 5 ? 4 : t < 19.75 ? 0 : t < 27.5 ? 2 : 4;
  Mat stat = count == 2                        ? ice
             : count == 0 || t >= 39 && !cover ? amberLED
                                               : seaLED;
  float travel = 4.16f * (1 - f);
  car = {-1.10, 0, .41f + travel};
  weight = {1.10, 0, .59f + 4.16f * f};
  drive = {0, 0, 7.512};
  carBase = car.z;
  stackBase = weight.z;
  if (!coordsOnly) {
    hall();
    shaft();
    wheelTrim(drive, travel);
    cage(car, t, count, stat);
    blocks(weight);
    sheave(travel, stat);
  }
  if (cover)
    return cam({-.016, 0, 3.83}, .211, .164, 5.68, 1.82);
  if (t < 5) {
    float q = t < 2.76 ? t / 2.76 : (t - 2.76) / 2.24;
    return cam({-.34, 0, 3.49f + .69f * (.5f - f)}, .213 - .44 * q,
               .256 - .352 * q, 5.089 + .551f * ease(q, 0, .84));
  }
  if (t < 11.12) {
    float s = ease(t, 8.25, 11.12);
    return cam(car + V{0, -.44f, .614f - .28f * s}, -.706 + .885 * s,
               .42 - .26 * s, 3.12 - .81 * s, 2);
  }
  if (t < 14) {
    float s = ease(t, 11.12, 14);
    return cam(weight + V{0, -.29f, .484f + .29f * s}, -.58 + .831 * s,
               .032 + .16 * s, 2.31 - .335 * s, 2.1);
  }
  if (t < 17)
    return cam({0, 0, 4.28f}, -.421 + .63 * ease(t, 14, 17), .192f,
               6.965 - .971 * ease(t, 14, 17));
  if (t < 19.75)
    return cam(drive - Y * .264, .852 - .918 * ease(t, 17, 19.75),
               -.161 + .302 * ease(t, 17, 19.75),
               3.138 - .55 * ease(t, 17, 19.75));
  if (t < 22.76)
    return cam(car + V{0, -.677, .62}, -.636 + .735 * ease(t, 19.75, 22.76),
               .283f, 3.28 - .85 * ease(t, 19.75, 22.76));
  if (t < 24.5)
    return cam({0, 0, 3.43}, .587 - .49 * ease(t, 22.76, 24.5), .168, 5.66);
  if (t < 27.5)
    return cam({0, 0, 3.54}, .096 - .324 * ease(t, 24.5, 27.5),
               .174 - .287 * ease(t, 24.5, 27.5),
               5.66 - .515 * ease(t, 24.5, 27.5));
  if (t < 30)
    return cam(car + V{0, -.577, .72}, .574 - .835 * ease(t, 27.5, 30), .144,
               3.146 - .726 * ease(t, 27.5, 30));
  if (t < 33)
    return cam({-.389f + .27f * ease(t, 30, 33), 0, 4.18f},
               -.551 + .64 * ease(t, 30, 33), .251f,
               5.314 + .806 * ease(t, 30, 33));
  if (t < 35.52)
    return cam(drive + V{.212f, -.217f, .034f},
               -.955 + .86 * ease(t, 33, 35.52), .39 - .54 * ease(t, 33, 35.52),
               1.974 + 1.124 * ease(t, 33, 35.52), 2.2);
  return cam({-.472f, 0, 3.801f}, .478 - .61 * ease(t, 39, 42.28),
             -.12 + .417 * ease(t, 39, 42.28), 5.914);
}
