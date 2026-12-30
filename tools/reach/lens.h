// Sky scattering, water, and late sunlight in metre coordinates.
float focal = 1.17f;
V hazeColor{.67, .53, .38};
V skybox(V d) {
  float k = sat(d.z * 2.2f);
  V a = hazeColor * (1 - k) + V{.039, .145, .285} * k;
  float disc = sat(d.dot(V{-.51, .825, .225}.norm()));
  return a + V{1, .51, .20} * (.73f * pw(disc, 4) + 3.7f * pw(disc, 9) +
                               (disc > .99976 ? 24 : 0));
}
Sample coast(V d, V o) {
  if (d.z > -.0001)
    return {skybox(d), 540, 1};
  float dep = (-16 - o.z) / d.z;
  if (dep < 0)
    return {skybox(d), 540, 1};
  V h = o + d * dep;
  float a = .45f * sinf(6 * h.x + 3 * h.y) + .34f * sinf(7 * h.y - h.x) +
            .24f * sinf(h.x * 15 + h.y * 22);
  V refl = {d.x + .05f * a, d.y, -d.z + .082f * a};
  V water = V{.018, .084, .098} * (1 + .18 * a) +
            skybox(refl.norm()) * (.11 + .51 * pw(1 + min(d.z, 0.f), 2));
  float fog = dep / (dep + 260);
  return {water * (1 - fog) + hazeColor * fog, dep, 1};
}
void survey(Camera cam, V eye, V right, V up, V dir, float dist, float time);
