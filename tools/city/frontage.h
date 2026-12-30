// Optional close-range detailing of the tower entrance and the twenty-floor
// hatch.
void frontage(V p, V w) {
  for (float sign : {-1.f, 1.f}) {
    V a = p + V{2.29f * sign, -.188, 1.501};
    box(a, {.221, .294, 3.05}, dark, .026);
    box(a - Y * .151, {.127, .041, 2.975}, steel, .013);
    for (int k = -4; k <= 4; k++)
      bolt(a + V{0, -.184f, .339f * k}, .031);
    V g = p + V{.667f * sign, -.252, 1.207};
    for (float z : {-.849f, .841f})
      box(g + Z * z, {1.273, .027, .031}, ink, .006);
    for (int k = -3; k <= 3; k++)
      bolt(g + V{sign * .579f, -.021f, k * .333f}, .018);
    box(g + X * (sign * .489), {.022, .049, 2.299}, brass, .006);
    for (int k = 0; k < 4; k++)
      box(g + V{0, -.012f, -1.045f + k * .038f}, {.768, .028, .016}, dark);
    V rail = p + V{sign * 1.739f, -.349, 1.054};
    for (float h : {-.59f, .59f})
      line(rail + Z * h, rail + Y * .174 + Z * h, .031, alloy);
    line(rail - Z * .609, rail + Z * .609, .042, steel);
    V s = w + V{.789f * sign, -.071f, .563};
    box(s, {.066, .083, 2.08}, alloy, .009);
    for (int j = 0; j < 6; j++)
      bolt(s + V{0, -.049f, .328f * j - .775f}, .016f);
  }
  for (int i = -3; i <= 3; i++)
    box(p + V{0, -.345f + i * .047f, .021}, {2.89, .029, .04}, steel, .006);
  box(p + V{0, -.172, 3.044}, {4.739, .438, .218}, dark, .02);
  box(p + V{0, -.381, 3.032}, {4.574, .049, .04}, ice);
  for (int j : {-1, 1}) {
    V a = p + V{j * 1.12f, -.141f, 2.708};
    box(a, {.579, .086, .328}, bluesteel, .015);
    quay::insignia(a - Y * .052, .24);
  }
  for (int k = 0; k <= 10; k++)
    bolt(w + V{.143f * k - .712f, -.589, .637}, .016);
  for (int j = -3; j <= 3; j++)
    box(w + V{.213f * j, -.37, .624}, {.03, .643, .032}, steel, .006);
  for (int j = -6; j <= 6; j++)
    bolt(w + V{.122f * j, -.771f, .69}, .012);
}
