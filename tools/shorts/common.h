// Shared workshop geometry and motion utilities. All times in seconds.
Mat coral{{.93, .064, .043}, .08, 50}, butter{{1, .59, .054}, .13, 60},
    sky{{.047, .51, .91}, .1, 64}, lilac{{.38, .17, .76}, .08, 57},
    forest{{.027, .29, .153}, .06, 30}, snow{{.95, .97, 1}, .13, 70},
    wood{{.40, .19, .093}, 0, 20}, sand{{.73, .51, .33}, .03, 35},
    rose{{.89, .25, .38}, .09, 64}, aqua{{.012, .51, .49}, .15, 60},
    navy{{.021, .048, .122}, .14, 50}, ice{{.75, .89, 1}, 0, 24, 2.4},
    sunset{{1, .33, .04}, 0, 26, 2.7};
V turnY(V a, float q) {
  return {a.x * cosf(q) + a.z * sinf(q), a.y, a.z * cosf(q) - a.x * sinf(q)};
}
V turnX(V a, float q) {
  return {a.x, a.y * cosf(q) - a.z * sinf(q), a.y * sinf(q) + a.z * cosf(q)};
}
void rotateSince(int start, V pivot, float q, bool side = false) {
  for (int i = start; i < (int)p.size(); i++) {
    p[i] = pivot + (side ? turnX(p[i] - pivot, q) : turnY(p[i] - pivot, q));
    n[i] = side ? turnX(n[i], q) : turnY(n[i], q);
  }
}
float bump(float t, float a, float b, float c, float d) {
  return ease(t, a, b) * (1 - ease(t, c, d));
}
void orb(V o, V r, Mat col, int N = 32) {
  for (int j = 0; j < N / 2; j++) {
    float a = -pi * .5f + tau * j / N, b = a + tau / N;
    V u;
    auto point = [](float theta, float phi) {
      return polar(phi) * cosf(theta) + Z * sinf(theta);
    };
    V v = point(b, 0);
    u = point(a, 0);
    V inv{1 / r.x, 1 / r.y, 1 / r.z};
    for (int i = 1; i <= N; i++) {
      V U = point(a, tau * i / N), Vv = point(b, tau * i / N);
      quad(o + u * r, o + U * r, o + Vv * r, o + v * r, col, (u * inv).norm(),
           (U * inv).norm(), (Vv * inv).norm(), (v * inv).norm());
      u = U;
      v = Vv;
    }
  }
}
void hoop(V o, float r, float tube, Mat c, V axis = Z, int seg = 64) {
  for (int j = 0; j < 14; j++) {
    float a = tau * j / 14, b = tau * (j + 1) / 14;
    band(o, r + tube * cosf(a), tube * sinf(a), r + tube * cosf(b),
         tube * sinf(b), c, seg, 0, axis);
  }
}
void beam(V a, V b, float w, float depth, Mat c, float bevel = .02) {
  V o = (a + b) * .5, d = b - a;
  int start = p.size();
  box(o, {w, depth, sqrtf(d.dot(d))}, c, bevel);
  rotateSince(start, o, atan2f(d.x, d.z));
}
void floorboards(float z, Mat col) {
  for (int j = -18; j <= 14; j++) {
    Mat b = col;
    b.c = b.c * (.92 + .067 * (j % 3));
    box({0, j * 2.3f, z - .22f}, {112, 2.30, .44}, b, .033);
    for (int i = 0; i < 4; i++)
      box({-28.f + 17 * i + 3 * (j % 3), 2.3f * j, z + .001f},
          {.025, 2.29, .004}, wood);
  }
}
void plant(V b, float scale, Mat c) {
  float s = scale;
  band(b, .75 * s, 0, .95 * s, 1.76 * s, c);
  cyl(b + Z * (1.72 * s), .89 * s, .12 * s, wood);
  hoop(b + Z * (1.75 * s), .92 * s, .061 * s, c);
  for (int i = 0; i < 11; i++) {
    V h = b + polar(2.40 * i) * s * (.78f + .28f * sinf(i * 11)) +
          Z * (s * (2.75 + .85f * sinf(i * 2.1f)));
    int st = p.size();
    orb(h, V{.29, .21, 1.02} * s, i % 2 ? forest : aqua, 16);
    rotateSince(st, h, .68 * cosf(i * 2.40));
    line(b + Z * 1.6 * s, h, .052 * s, forest);
  }
}
void windowWall(float y, Mat wall, Mat skycolor) {
  box({0, y + 1, 7}, {134, 1, 40}, wall);
  for (int i = -4; i <= 4; i++) {
    float x = i * 10;
    box({x, y, 8}, {8.9, .19, 12}, skycolor, .081);
    for (int j = 0; j < 5; j++)
      box({x, y - .17f, 3.8f + j * 2.16f}, {9.29, .22, .14}, ivory, .05);
    box({x, y - .12f, 8.04}, {.21, .33, 12.4}, ivory, .074);
    box({x, y - .35f, 1.94}, {9.8, .8, .33}, ivory, .07);
  }
}
