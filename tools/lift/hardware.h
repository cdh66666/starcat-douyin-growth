// Finish kit for the freight module. All ornaments belong to their moving part.
void stencil(V p, float width) {
  box(p, {width, .01f, width * .336f}, ivory, .002);
  for (int j = -7; j <= 7; j++) {
    float w = width * (.01f + .004f * (hash32(61 + j) % 6));
    box(p + V{width * .051f * j, -.0058f, 0}, {w, .003f, width * .245f}, ink);
  }
}
void trimCar(V u) {
  for (float s : {-1.f, 1.f}) {
    V p = u + V{.848f * s, -.756, .868};
    box(p, {.083, .052, 1.628}, alloy, .009);
    box(p - Y * .029, {.044, .014, 1.481}, ink, .004);
    for (int j = 0; j <= 5; j++)
      bolt(p + V{0, -.044f, .283f * j - .707f}, .021);
    for (int j : {-1, 1}) {
      V a = p + Z * (j * .752f);
      box(a - Y * .049, {.123, .046, .124}, paint, .012);
      bolt(a - Y * .079, .027);
    }
    // Handrail and standoff returns along the side wall.
    V a = u + V{s * .78f, -.524f, .797}, b = a + Y * 1.065;
    for (V v : {a, b}) {
      line(v, v + X * (s * .086), .028, steel);
      orb(v, {.029, .029, .029}, chrome, 12);
    }
    line(a, b, .028, chrome);
    V v = u + V{s * .76f, -.637, 1.839};
    line(v, v + Y * 1.332, .036, dark);
    for (int j = 0; j < 3; j++)
      box(v + Y * (.117 + j * .554), {.146, .048, .095}, alloy, .009);
  }
  V b = u + V{0, -.807, 1.738};
  box(b, {.392, .052, .166}, ink, .012);
  quay::insignia(b - Y * .031, .158);
  for (int j : {-1, 1})
    bolt(b + V{.157f * j, -.032, 0}, .016);
  stencil(u + V{.471, -.797, .006}, .132);
  for (int j = -8; j <= 8; j++) {
    V p = u + V{.091f * j, -.586, .003};
    box(p, {.047, .312, .005}, dark);
  }
  for (int i = 0; i < 3; i++) {
    V a = u + V{-.318f + .32f * i, .459f, .905};
    box(a, {.103, .079, 1.42}, alloy, .009);
    box(a - Y * .05, {.036, .026, 1.358}, ink, .006);
    for (int k = 0; k < 6; k++)
      bolt(a + V{0, -.072f, .257f * k - .654f}, .019);
  }
  for (int j : {-1, 1}) {
    V a = u + V{.636f * j, .56, 1.004};
    box(a, {.068, .058, 1.179}, ice, .012);
  }
}
void feeder(V u, float t) {
  // Rollers align with the receiving surface only during the loading shots.
  float h = t < 25 ? 0 : .604f;
  V a = u + Z * h;
  for (int j = 0; j < 17; j++) {
    float y = -.82f - .111f * j;
    cyl(a + V{0, y, -.053}, {.05}, 1.673, steel, .005, 20, 0, X);
    for (int k : {-1, 1})
      cyl(a + V{k * .651f, y, -.053}, .051, .047, ink, .002, 16, 0, X);
  }
  for (int k : {-1, 1}) {
    V v = a + V{k * .845f, -1.705, -.073};
    box(v, {.082, 1.884, .184}, paint, .014);
    for (int j = 0; j < 8; j++)
      box(v + V{0, .226f * j - .799f, .097}, {.085, .103, .012}, rubber);
  }
}
void wheelTrim(V o, float travel) {
  int i = p.size();
  for (float r : {.304f, .316f, .986f, .999f})
    hoop(o - Y * .255, r, .005, chrome, Y);
  for (int j = 0; j < 8; j++) {
    V v = turnY(Z, tau * j / 8);
    hoop(o + v * .71 - Y * .302, .173, .012, copperwire, Y);
    for (int k : {-1, 1}) {
      V q = turnY(v, .283f * k);
      bolt(o + q * .836 - Y * .248, .027);
    }
  }
  for (int j = 0; j < 72; j++) {
    V v = turnY(Z, tau * j / 72);
    line(o + v * .942 - Y * .288,
         o + v * (j % 6 == 0 ? 1.018 : .976) - Y * .288, .008,
         j % 6 == 0 ? ivory : brass);
  }
  rotateSince(i, o, travel / 1.1f);
  for (float s : {-1.f, 1.f}) {
    V a = o + V{s * 1.345f, .128, .12};
    box(a, {.23, .626, 1.36}, ink, .027);
    box(a - Y * .332, {.178, .113, 1.278}, bluesteel, .021);
    for (int j = 0; j < 7; j++)
      bolt(a + V{0, -.412f, -.513f + j * .171f}, .039);
    climb::hose(a + Z * .5, a + Z * 1.95, a - X * s * 1.31 + Z * 1.41,
                o + Y * .635 + Z * .44, .041, copperwire);
    climb::hose(a + Z * .403, a + Z * 1.73, a - X * s * 1.11 + Z * 1.51,
                o + Y * .524 + Z * .33, .054, ink);
  }
}
void shaft() {
  for (int k = 0; k < 7; k++) {
    float z = 1.57f * k - .38f;
    box({0, 1.824f, z}, {5.07, .192, .127}, steel);
    for (float s : {-1.f, 1.f}) {
      V c = {s * 1.142f, 1.619f, z};
      beam(c + V{-.976f * s, 0, .061}, c + V{.943f * s, 0, 1.474}, .103, .132,
           bluesteel, .012);
      for (int j : {-1, 1}) {
        V a = c + X * (.92f * j);
        box(a, {.274, .103, .316}, alloy, .018);
        for (int i : {-1, 1})
          bolt(a - Y * .066 + Z * (i * .085), .043);
      }
      box(c + V{0, .155, .231}, {1.462, .079, .077},
          k % 3 ? steel : climb::tungsten, .01);
      V d = {2.304f * s, -.327f, z + .784f};
      box(d, {.208, .362, 1.426}, dark, .022);
      box(d - Y * .19, {.143, .047, 1.273}, alloy, .013);
      for (int j = -2; j <= 2; j++)
        bolt(d - Y * .217 + Z * (j * .238), .036);
      box(d + Z * .716, {.257, .416, .158}, paint, .016);
      box(d + Z * .716 - Y * .226, {.161, .027, .049}, ivory);
    }
  }
  for (int k = 0; k < 4; k++) {
    float y = 1.13f + .066f * k;
    V v = {1.93f - .094f * k, y, 0};
    line(v - Z * .4, v + Z * 9.41, .031, k % 2 ? steel : copperwire);
    for (int j = 0; j < 7; j++)
      cyl(v + Z * (j * 1.271), .05, .057, ink, .006, 14);
  }
}
