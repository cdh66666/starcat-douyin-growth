#include "../city/frontage.h"
// Revision 03 uses the lower service strip and upper sill without replacing v2.

void corridor(float t) {
  for (int j = 0; j < 12; j++) {
    V v = L01 + V{2.94f + .89f * j, -.551f, .056f};
    float a = 35.59f + .164f * j;
    bool on = t >= a;
    box(v, {.856, .89, .106}, ink, .018);
    for (int k : {-1, 1}) {
      bolt(v + V{.361f * k, .187f, .292}, .028);
      bolt(v + V{.361f * k, .187f, .669}, .028);
    }
    box(v + Z * .058, {.782, .772, .02}, on ? amberLED : alloy);
    for (int k = -3; k <= 3; k++)
      box(v + V{.096f * k, 0, .084}, {.024, .81, .023}, dark);
    box(v + V{0, .39, .43}, {.852, .17, .853}, bluesteel, .02);
    box(v + V{0, .282, .47}, {.687, .073, .585}, ink, .025);
    for (int i = -1; i <= 1; i++)
      box(v + V{0, .228f, .47f + .136f * i}, {.515, .062, .087},
          on ? climb::tungsten : dark, .012);
  }
}
void lip() {
  V a = W20 + Z * .69;
  box(a - Y * .356, {1.595, .745, .102}, quay::ceramic, .016);
  box(a - Y * .725, {1.622, .062, .133}, ink, .012);
  for (int i = -6; i <= 6; i++)
    box(a - Y * .759 + X * (i * .122), {.076, .012, .089}, paint);
  box(a + V{0, -.04, .441}, {1.555, .058, .778}, glass, .021);
  for (int s : {-1, 1})
    box(a + V{.733f * s, -.072, .394}, {.052, .033, .72}, alloy);
  box(a + V{0, -.067, .805}, {1.512, .06, .08}, steel);
}
void neighborhood(float t) {
  restored = t >= 6.61;
  reachSill =
      bump(t, 44.47, 45.24, 45.66, 46.16) + bump(t, 46.48, 47.04, 47.44, 47.99);
  district(11 + t * .069, 3);
  corridor(t);
  lip();
  frontage(L01, W20);
}
