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

// Stylized hand rig, local origin on the index fingertip. The other fingers
// fold at both knuckles. A narrow nail and sweater cuff show the orientation.
void fingerBone(V a, V b, float r0, float r1, Mat c) {
  V k = (b - a).norm(), right = k.cross(fabsf(k.y) > .92 ? X : Y).norm(),
    up = k.cross(right);
  V last = right;
  for (int j = 1; j <= 24; j++) {
    V next = right * cosf(j * tau / 24) + up * sinf(j * tau / 24);
    quad(a + last * r0, a + next * r0, b + next * r1, b + last * r1, c, last,
         next, next, last);
    last = next;
  }
  orb(a, W * r0, c, 20);
  orb(b, W * r1, c, 20);
}
void pointHand(V tip, float scale, float bend, Mat sleeve) {
  int start = p.size();
  Mat skin{{.92, .456, .252}, .02, 28}, nail{{1, .649, .494}, .015, 38},
      crease{{.63, .221, .105}, .02, 19};
  V a{0, 0, .298}, b{0, .031f, 1.14f}, c{-.04f, .22f, 1.98f},
      d{-.19f, .58f, 2.79f};
  fingerBone(a, b, .298, .316, skin);
  fingerBone(b, c, .316, .343, skin);
  fingerBone(c, d, .343, .39, skin);
  orb({0, -.285, .53}, {.224, .045, .312}, nail, 32);
  for (int i = 0; i < 2; i++)
    orb({0, -.282f, 1.059f + i * .103f}, {.165, .009, .012}, crease, 16);
  // Knuckles turn away from the camera toward the sleeper's wrist.
  orb({-.98f, .987f, 3.448f}, {1.42, .72, 1.16}, skin);
  for (int i = 0; i < 3; i++) {
    float x = -.81f - .60f * i;
    V A{x, .179f, 2.47f + .158f * i}, B{x + .074f, -.025f, 3.09f + .096f * i},
        C{x + .121f, .604f, 3.615f}, D{x, .695f, 2.63f + .11f * i};
    fingerBone(B, C, .333 - .022 * i, .37 - .028 * i, skin);
    fingerBone(A, B, .323 - .023 * i, .333 - .022 * i, skin);
    fingerBone(A, D, .314 - .024 * i, .27 - .022 * i, skin);
    orb(B + V{.021f, -.308f + .021f * i, .038f},
        {.193f - .011f * i, .027f, .167f}, nail, 16);
  }
  fingerBone({.06, 1.1, 3.77}, {.556, 1.02, 3.08}, .454, .392, skin);
  fingerBone({.556, 1.02, 3.08}, {.598, .58, 2.67}, .392, .30, skin);
  orb({.612, .293, 2.684}, {.182, .038, .216}, nail, 16);
  fingerBone({-.99, 1.3, 3.74}, {-1.05, 2.08, 4.57}, .84, .89, skin);
  V wrist{-1.05, 2.08, 4.57};
  int cuff = p.size();
  cyl(wrist + Z * 13.43, 1.169, 27.1, sleeve, .223);
  for (float z : {-.07f, .11f, .28f, .46f})
    cyl(wrist + Z * z, 1.19, .16, z > .38 ? ivory : sleeve, .045);
  rotateSince(cuff, wrist, -.82, true);
  for (int j = start; j < (int)p.size(); j++) {
    p[j] = tip + turnY(p[j] * scale, bend);
    n[j] = turnY(n[j], bend);
  }
}
