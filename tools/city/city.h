#include "coordinates.h"
namespace quay {
#include "../reach/river.h"
}
namespace climb {
#include "../grip/wall.h"
}
const bool coordsOnly = getenv("METRICS_ONLY");
V truck, location;
void survey(Camera cam, V eye, V right, V up, V dir, float dist, float time) {
  if (!getenv("PROJECTIONS"))
    return;
  fprintf(stderr, "@ %i", int(time * 24 + .5));
  for (V v : {V{50, 0, 0}, T01 + Z * 33, L01 + Z * 2.7, W20, truck + tool,
              location, RR01, BR01, V{100, 0, 0}, T01, truck}) {
    V q = v - eye;
    float factor = 1080 * dist / (cam.width * q.dot(dir));
    fprintf(stderr, " %.1f %.1f", 540 + q.dot(right) * factor,
            960 - q.dot(up) * factor);
  }
  fprintf(stderr, "\n");
}
bool restored=false;
float reachSill=0;
void lift(V p0, float t) {
  Mat lampState=restored ? climb::leaf : red;
  box(p0 + V{0, .02, 1.48}, {4.83, .26, 2.96}, dark, .045);
  for (float sign : {-1.f, 1.f}) {
    V c = p0 + V{sign * .667f, -.165, 1.204};
    box(c, {1.31, .128, 2.4}, alloy, .024);
    box(c + Y * (-.066), {1.25, .028, 2.28}, steel, .01);
    box(c + X * (sign * .471) - Y * .09, {.031, .05, 2.23}, ink);
    box(c + X * (sign * .854) - Y * .01, {.092, .072, 2.42}, amber);
    for (int j = -2; j <= 2; j++)
      box(c + X * (sign * .985) + Z * (j * .406) - Y * .072, {.061, .044, .29},
          lampState);
  }
  box(p0 + V{0, -.16, 2.688}, {1.33, .119, .407}, ink, .018);
  for (int i = -3; i <= 3; i++)
    box(p0 + V{i * .116f, -.231, 2.683}, {.071, .035, .071}, lampState);
  box(p0 + V{1.81, -.165, 1.253}, {.313, .12, .642}, ink, .021);
  for (int i : {-1, 1})
    climb::disk(p0 + V{1.81, -.233f, 1.24f + i * .13f}, .073, .012, lampState);
  if(restored)return;
  for (float k : {-.21f, .21f}) {
    int ix = p.size();
    V c = p0 + V{0, -.281, 1.239};
    box(c, {2.768, .037, .085}, amber);
    rotateSince(ix, c, k);
  }
}
void tower(float t, bool reached) {
  using namespace climb;
  V o = T01;
  float H = pitchFloor * floors;
  box(o + V{0, 6.4f, H * .5f}, {17, 12, H}, skyline);
  for (int i = 0; i < floors; i++) {
    V f = o + Z * (i * pitchFloor);
    box(f + V{0, 6.14, 0}, {17.53, 12.44, .238}, steelblue);
    box(f + V{0, .17, 1.64}, {17.19, .16, 3.19}, dark);
    for (int k = -4; k <= 4; k++) {
      Mat pane = hash32(i * 19 + k + 100) % 6 == 1
                     ? tungsten
                     : Mat{{.031, .091, .132}, .52, 143, .051};
      if (k == -2 || k == -3)
        pane = glass;
      box(f + V{k * 1.72f, .067, 1.603}, {1.612, .051, 2.747}, pane);
      box(f + V{k * 1.72f, .026, 2.978}, {1.58, .059, .054}, steel);
    }
    box(f + V{-4.3f, .01f, 1.595f}, {1.645, .043, 2.82},
        i == floors - 1 && reached ? teal : glass);
    box(f + V{-5.48f, -.19, 1.625}, {.24, .223, 2.97}, reached ? leaf : amber);
    box(f + V{0, -.047, .115}, {17.44, .092, .054}, alloy);
    for (float k : {-1.f, 1.f}) {
      box(f + V{k * 8.652f, 6.32, 1.68}, {.166, 11.91, 2.9}, dark);
      for (int j = 0; j < 6; j++)
        box(f + V{k * 8.762f, 1.28f + j * 1.99f, 1.68f}, {.056, 1.844, 2.47},
            (j + i * 3) % 9 == 0 ? tungsten : glass);
    }
  }
  for (int k = -5; k <= 5; k++)
    box(o + V{k * 1.72f, -.078f, H * .5f}, {.092, .182, H}, alloy);
  for (int i : {-1, 1}) {
    box(o + V{i * 8.76f, .06f, H * .5f}, {.29, .68, H}, amber);
    box(o + V{i * 1.91f, -.018f, H * .5f + 1.61f}, {.21, .176, H - 3.29f},
        amber);
    box(o + V{i * 6.34f, 4.52f, H + 1.121f}, {2.21, 3.87, 2.22}, climb::shell);
    line(o + V{i * 6.34f, 4.52f, H}, o + V{i * 6.34f, 4.52f, H + 5.2f}, .054,
         steel);
    orb(o + V{i * 6.34f, 4.52f, H + 5.2f}, {.144, .144, .144}, red);
  }
  box(o + V{0, 6.28f, H}, {17.88, 12.94, .52}, dark);
  box(o + V{0, -.238f, H - 1.735f}, {3.39, .258, 3.3}, ink);
  quay::insignia(o + V{0, -.404f, H - 1.64f}, 3.25);
  lift(L01, t);
}
void district(float t, int version) {
  bool arrived = t >= 6;
  truck =
      startRover + X * ((endRover.x - startRover.x - 3.94f) * ease(t, 0, 6));
  if (version == 1)
    truck = startRover;
  if (t >= 6)
    truck = endRover - X * (3.94f * (1 - ease(t, 6, 8.19)));
  location = arrived ? W20 : R02;
  if (coordsOnly)
    return;
  quay::city(t + 9, true, true);
  quay::stand(100);
  if (version >= 2) {
    tower(t, arrived);
    for (int i = 0; i < 29; i++) {
      V u{100.f + i * 3.1f, -2.15f, 0};
      box(u + Z * .008, {1.86, .096, .015}, butter);
      box(u - Y * 5.4f + Z * .008, {3.1, .086, .015}, ivory);
      box(u - Y * 8.1f + Z * .009, {.05, 5.29, .015}, ivory);
      if (i % 4 == 0) {
        V post = u - Y * 5.72;
        line(post, post + Z * 4.2, .061, steel);
        box(post + Z * 4.2, {.18, .84, .107}, dark);
        box(post + Z * 4.14 + Y * .21, {.169, .38, .034}, ice);
      }
    }
    for (int i = 0; i < 18; i++) {
      V q{103 + i * 5.f, -22, 1.58};
      box(q, {4.9, 2.63, 3.16}, i % 4 ? teal : quay::cargo, .045);
      for (int b = -7; b <= 7; b++)
        box(q + V{b * .3f, -1.32, 0}, {.041, .042, 2.98}, dark);
    }
    V a = location - Y * .177;
    climb::pod(a, t, false);
    for (int k : {-1, 1})
      for (int j : {-1, 1}) {
        V v = location + V{.475f * k, 0, .321f * j};
        float searching=(k==1 && j==1)?reachSill:0;
        v=v+V{0,-.154,.14}*searching;
        climb::leg(a + V{.201f * k, .012, .227f * j}, v - Y * .156, k);
        climb::suction(v, searching>.04 ? sunset : climb::leaf, searching);
      }
  }
  quay::rover(truck, t, 1.62, 0, truck.x, t < 8.19 && version >= 2);
  quay::arm(truck + Z * 1.62, tool.x, 0, 0);
  quay::package(truck + tool);
}
Camera episode(float t) {
  sun = V{-.62, -.49, .53}.norm();
  focal = 1.18;
  hazeColor = {.192, .299, .38};
  district(t, t >= 11.04f ? 1 : 2);
  if (t >= 11) {
    focal = 1.34;
    return {{70, 3, 9}, -.59, 1.03, 153, .42};
  }
  if (t < 2.64) {
    float s = ease(t, 0, 2.64);
    focal = 1.03;
    return {{70 + 28 * s, 1, 13 + 9 * s},
            -1.055f + .419f * s,
            .563f - .185f * s,
            86.f + 11 * s,
            .53};
  }
  if (t < 4.625) {
    float s = ease(t, 2.64, 4.625);
    return {T01 + V{0, 0, 35 - 18 * s}, -.75f + .313f * s, .08f + .46f * s,
            52.f - 25 * s, .72};
  }
  if (t < 6) {
    float s = ease(t, 4.625, 6);
    return {L01 + V{0, -.19f, 1.558f}, .51f - .3f * s, .139, 4.75f - 1.47f * s,
            2.44};
  }
  if (t < 8.42) {
    float s = ease(t, 6, 8.42);
    return {truck + V{-.035f, 0, 1.27f}, .639f - .996f * s, .21f - .168f * s,
            2.35f + 1.51f * s, 1.81};
  }
  float s = ease(t, 8.42, 11);
  return {T01 + V{-1, 0, 31 + 2 * s}, -.71f + .52f * s, .24f - .246f * s,
          58.f + 1.f * s, .62};
}
