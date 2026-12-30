// EXP 01, span and recovery. +x points to the opposite bank.
Mat hazard{{.83, .215, .017}, .19, 60}, slate{{.11, .145, .177}, .77, 140},
    ceramic{{.62, .638, .59}, .36, 89}, road{{.12, .13, .145}, .04, 15},
    cement{{.264, .263, .246}, 0, 18}, sea{{.024, .081, .097}, .16, 40},
    lamp{{.8, .9, 1}, 0, 60, 5}, cargo{{.63, .041, .008}, .25, 54},
    lightbar{{.04, .57, 1}, 0, 65, 3.7};
V tailfoot, tip, anchor, casepos, mount;
float sagshape(float u);
const bool coordsOnly=getenv("METRICS_ONLY");
void survey(Camera cam, V eye, V right, V up, V dir, float dist, float time) {
  if (getenv("PROJECTIONS")) {
    auto mark = [&](V v) {
      V q = v - eye;
      float s = 1080 * dist / (q.dot(dir) * cam.width);
      fprintf(stderr, " %.1f %.1f", 540 + q.dot(right) * s,
              960 - q.dot(up) * s);
    };
    fprintf(stderr, "@ %i", int(time * 24 + .5));
    mark(tailfoot);
    mark(tip);
    mark(anchor);
    mark(casepos);
    mark({tailfoot.x,tailfoot.y,0});
    mark(mount);
    mark({mount.x,0,0});
    mark({casepos.x,0,0});
    mark({tip.x,tip.y,mount.z});
    for (int i=0;i<=32;i++){
       float q=i/32.f;
       mark({mount.x+q*(tip.x-mount.x),0,mount.z+(tip.z-mount.z)*sagshape(q)});
    }
    fprintf(stderr, "\n");
  }
}
void stripe(V o, float w, float h, Mat c) { box(o, {w, .006f, h}, c); }
void stud(V o, float r = .022f) {
  cyl(o, r, r * .5, alloy, .002, 6, .3, Y);
  cyl(o - Y * (.26 * r), r * .54, .003, rubber, 0, 6, .3, Y);
}
void insignia(V o, float w) {
  // Folded, feline chevron. A pair of machined cut-outs.

  for (float s : {-1.f, 1.f}) {
    V d = o + X * s * w * .38;
    quad(d + Z * w * .37, d - Z * w * .22, o - Z * w * .36, o + Z * w * .06,
         ivory);
    line(d - X * s * w * .06 - Y * .003 - Z * w * .045,
         o + X * s * w * .12 - Z * w * .14 - Y * .003, .042 * w, ink);
  }
}
void wheel(V o, float phase, float side) {
  cyl(o, .194, .146, rubber, .024, 44, 0, Y);
  for (int j = 0; j < 28; j++) {
    float a = tau * j / 28 + phase;
    V v = o + turnY(Z * .194, a);
    int i = p.size();
    box(v, {.032, .147, .024}, ink);
    rotateSince(i, v, a);
  }
  V d = o + Y * (side * .078);
  cyl(d, .15, .024, slate, .005, 36, 0, Y);
  cyl(d + Y * (side * .013), .13, .015, alloy, .004, 36, 0, Y);
  for (int j = 0; j < 7; j++) {
    float a = tau * j / 7 + phase;
    V v = d + Y * (side * .023) + turnY(Z * .093, a);
    cyl(v, .022, .014, rubber, .002, 12, 0, Y);
  }
  cyl(d + Y * side * .028, .06, .024, hazard, .006, 8, phase, Y);
  cyl(d + Y * side * .043, .033, .019, ink, .003, 6, phase, Y);
}
void rover(V o, float t, float mast, float pin, float travel, bool rolling) {
  box(o + V{-.716, 0, .326}, {1.28, .811, .322}, slate, .055);
  box(o + V{-.716, 0, .536}, {1.32, .835, .226}, ceramic, .056);
  box(o + V{-.716, 0, .451}, {1.34, .846, .042}, ink, .009);
  box(o + V{-.724, 0, .625}, {1.12, .784, .088}, hazard, .021);
  for (float s : {-1.f, 1.f}) {
    for (float x : {-1.17f, -.316f}) {
      wheel(o + V{x, .439f * s, .205}, travel / .205f, s);
      box(o + V{x, .448f * s, .442}, {.465, .204, .052}, slate, .016);
      box(o + V{x, .541f * s, .459}, {.32, .029, .026}, hazard, .006);
    }
    for (float x : {-1.432f, -.051f}) {
      V a = o + V{x, .336f * s, .362f};
      box(a, {.174, .154, .218}, ink, .018);
      a.z += rolling ? .16f : 0;
      cyl(a - Z * .117, .049, .358, chrome, .005, 18);
      box(a - Z * .33, {.162, .198, .064}, dark, .014);
      box(a - Z * .294, {.133, .126, .013}, butter, .003);
      cyl(a + Z * (.31f - .218f * pin), .042, .32, steel, 0, 16);
      cyl(a + Z * (.477f - .218f * pin), .063, .049, hazard, .005, 6, t * 17);
      box(a - Y * .081, {.11, .021, .035}, pin > .93 ? mint : amber, .005);
    }
  }
  V badge = o + V{-.735, -.426, .553};
  box(badge, {.30, .025, .119}, ink, .008);
  insignia(badge - Y * .014, .128);
  for (int j = 0; j < 8; j++)
    box(o + V{-.841f + .029f * j, -.412, .351}, {.014, .014, .096}, rubber);
  for (float x : {-1.19f, -.946f, -.525f, -.275f})
    stud(o + V{x, -.421, .561}, .016);
  V q = o + V{-.206, 0, .665};
  cyl(q, .207, .084, ink, .011);
  cyl(q + Z * .056, .188, .049, hazard, .007);
  box(q + Z * .356, {.305, .34, .657}, slate, .034);
  for (float s : {-1.f, 1.f}) {
    cyl(q + V{0, .167f * s, .48}, .031, .81, steel, .008, 16);
    box(q + V{0, .178f * s, .332}, {.105, .026, .466}, hazard, .006);
  }
  box(q + Z * (mast - .824f), {.207, .224, .916}, steel, .021);
  V head = o + V{-.218, 0, mast};
  box(head, {.454, .418, .346}, hazard, .053);
  box(head + Z * .144, {.33, .387, .073}, dark, .022);
  cyl(head, .141, .45, ink, .006, 32, 0, Y);
  cyl(head, .121, .467, alloy, .006, 32, 0, Y);
  cyl(head, .077, .49, dark, .006, 12, t, Y);
  cyl(head, .044, .496, lightbar, .002, 32, 0, Y);
  V cab = o + V{-.972, 0, .725};
  box(cab, {.54, .606, .14}, slate, .025);
  for (int j = 0; j < 9; j++)
    box(cab + V{-.201f + .05f * j, -.305, .004}, {.025, .017, .097}, rubber);
  cyl(cab + Z * .13, .111, .239, dark, .009);
  cyl(cab + Z * .222, .127, .044, chrome, .009);
  V g = cab + Z * .379;
  int start = p.size();
  box(g, {.465, .451, .304}, ceramic, .072);
  box(g - Y * .187, {.427, .121, .228}, ink, .044);
  for (float s : {-1.f, 1.f}) {
    V b = g + V{.108f * s, -.249, .015};
    cyl(b, .081, .046, slate, .009, 32, 0, Y);
    cyl(b - Y * .03, .064, .028, glass, .005, 32, 0, Y);
    hoop(b - Y * .046, .045, .0048, lightbar, Y, 28);
    orb(b - Y * .05 + V{-.014, 0, .01}, {.009, .005, .009}, lamp, 12);
    beam(g + V{.14f * s, 0, .12}, g + V{.192f * s, 0, .27}, {.056}, .102, slate,
         .009);
    box(g + V{.19f * s, 0, .269}, {.049, .105, .025}, hazard, .005);
  }
  stripe(g + V{0, -.252, -.071}, .076, .011, pin > .9 ? mint : sunset);
  float yaw = .48 + .39f * sin(1.47f * t) + .48 * ease(t, 4.05, 5.27);
  for (int i = start; i < (int)p.size(); i++) {
    auto rot = [&](V v) {
      return polar(yaw) * v.x + polar(yaw + pi * .5) * v.y + Z * v.z;
    };
    p[i] = g + rot(p[i] - g);
    n[i] = rot(n[i]);
  }
}
void package(V q) {
  // q is the center of the top grip.
  V o = q - Z * .236;
  box(o, {.462, .357, .305}, cargo, .029);
  box(o + Z * .109, {.476, .365, .045}, rubber, .009);
  for (float s : {-1.f, 1.f}) {
    for (float j : {-1.f, 1.f}) {
      box(o + V{.19f * s, .145f * j, .001}, {.064, .088, .325}, slate, .008);
      box(o + V{.19f * s, .181f * j, .096}, {.044, .026, .088}, steel, .004);
    }
    box(q + V{.075f * s, 0, -.046}, {.02, .04, .108}, steel, .005);
  }
  box(q, {.191, .042, .035}, steel, .006);
  stripe(o + V{0, -.182, .004}, .213, .10, ink);
  stripe(o + V{0, -.186, -.025}, .18, .009, butter);
  insignia(o + V{0, -.187, .011}, .073);
  for (int i = 0; i < 6; i++)
    stripe(o + V{-.108f + .041f * i, -.182, -.105}, .016, .03, hazard);
}
void clampHead(V o, float open) {
  box(o, {.272, .297, .217}, ceramic, .028);
  box(o + X * .09, {.123, .303, .15}, slate, .012);
  for (int i = -1; i <= 1; i++)
    box(o + V{.092, -.154, .033f * i}, {.065, .012, .012}, lightbar);
  cyl(o - Z * .14, .114, .073, ink, .007, 32);
  cyl(o - Z * .175, .092, .048, brass, .004, 32);
  box(o - Z * .242, {.30, .136, .094}, slate, .011);
  for (float s : {-1.f, 1.f}) {
    V j = o + V{(.108f + .071f * open) * s, 0, -.263};
    box(j, {.074, .148, .086}, hazard, .008);
    stud(j - Y * .074);
    V v = j - Z * .14;
    box(v, {.028, .097, .228}, alloy, .004);
    box(v - X * s * .006 - Z * .087, {.023, .114, .07}, rubber, .004);
    box(v - X * s * .028 - Z * .107, {.082, .075, .019}, hazard, .003);
    stripe(v - Y * .05, .015, .098, butter);
  }
}
float sagshape(float u) { return u * u * (6 - 4 * u + u * u) / 3; }
void arm(V a, float len, float fall, float open) {
  auto at = [&](float x) { return a + X * x - Z * (fall * sagshape(x / len)); };
  int pieces = 1 + int(len / .75f);
  for (int i = 0; i < pieces; i++) {
    float x = i * .75, y = min(len, x + .75f);
    if (y - x < .001)
      continue;
    V l = at(x), r = at(y);
    beam(l, r, .143, .156, len > 12 ? hazard : slate, 0);
    beam(l - Z * .043 - Y * .079, r - Z * .043 - Y * .079, .019, .009,
         len > 12 ? ink : hazard, 0);
    for (float s : {-1.f, 1.f})
      line(l + V{0, .067f * s, .069}, r + V{0, .067f * s, .069}, .014, chrome);
    if (len - x > .15) {
      int b = p.size();
      box(l, {.075, .185, .183}, alloy, .009);
      box(l + X * .025, {.022, .19, .19}, hazard, .006);
      rotateSince(b, l, atanf((l.z - r.z) / (y - x)));
    }
  }
  tip = at(len);
  clampHead(tip, open);
}

void city(float t, bool river, bool bridge) {
  // Paired quays, flanking inspection road, layered urban basin.
  for (int j = 0; j < 62; j++) {
    unsigned h = hash32(170 + j * 153);
    float x = -120 + (j % 18) * 20 + (h % 9), y = 47 + 33 * (j / 18) + (h % 20);
    if (j >= 54) {
      x = (j % 2 ? -122 : 218) + (j % 5) * 4;
      y = -63 + 16 * (j - 54);
    }
    float high = (h % 62) + 7;
    Mat facade{{.085f + (h % 31) * .005f, .128f + (h % 21) * .005f,
                .179f + (h % 24) * .004f},
               .23,
               46,
               -1};
    box({x, y, high * .5f - 16}, {13, 14, high}, facade);
    box({x, y, high - 16}, {13.5, 14.5, .6}, alloy);
    box({x, y, high - 15}, {7, 6, 3}, dark);
    if (j % 4 == 0) {
      line({x, y, high - 15}, {x, y, high - 8}, .18, alloy);
      box({x, y, high - 8}, {.43, .43, .54}, red);
    }
  }
  for (int j = 0; j < 2; j++) {
    float edge = j ? (river ? 100.31f : 99.67f) : (river ? .19f : 13.f);
    float sign = j ? 1 : -1;
    box({edge + sign * 46, 0, -9.4}, {92, 54, 18.45}, cement);
    box({edge + sign * 46, 0, -.09}, {92, 54, .18}, road);
    for (int i = -12; i <= 12; i++) {
      float y = i * 2;
      box({edge + sign * .12f, y, -8}, {.33, .27, 16}, slate);
      box({edge + sign * .081f, y, -.11}, {.188, 2, .17}, i % 2 ? hazard : ink);
      box({edge + sign * .15f, y, .002}, {.07, 2, .004}, butter);
      if (i % 4 == 2) {
        V o{edge + sign * .52f, y, 0};
        cyl(o + Z * 1.29, .045, 2.6, slate, 0, 10);
        box(o + Z * 2.56, {.22, .22, .21}, lamp);
        box(o + Z * 2.71, {.29, .29, .073}, ink);
      }
    }
    for (int k = 0; k < 12; k++) {
      float x = edge + sign * (.5f + 2 * k);
      for (float y : {-1.32f, 1.32f})
        box({x, y, .003}, {1.33, .095, .006}, sand);
      box({x, 0, .001}, {.011, 14, .002}, ink);
      if (k % 2 == 0) {
        V v{x, 8 + 3.f * (k % 3), 1.56};
        box(v, {5.6, 3, 3.12}, k % 4 ? teal : cargo, .04);
        for (int a = -9; a <= 9; a++)
          box(v + V{a * .284f, -1.5, 0}, {.083, .064, 2.92},
              k % 4 ? sea : wood);
      }
    }
  }
  if (river)
    box({100.2, 0, -.09}, {1.04, 1.48, .18}, slate, .018);
  float roadY = bridge ? 0 : 5;
  box({50, roadY, -.47}, {100, 3.7, .94}, cement);
  box({50, roadY, -.04}, {100, 3.66, .08}, road);
  for (float sign : {-1.f, 1.f}) {
    float y = roadY + sign * 1.72f;
    box({50, y, .002}, {100, .107, .004}, butter);
    box({50, y, .77}, {100, .06, .061}, alloy);
    box({50, y, .32}, {100, .045, .042}, alloy);
    for (int j = 0; j < 40; j++) {
      V o{j * 2.5f + .86f, y, .414};
      box(o, {.054, .06, .84}, steel);
      if (j % 4 == 0) {
        box(o + Z * .44, {.116, .094, .104}, sunset);
        box(o - Z * 8.46 - Y * (sign * .53), {1.2, .84, 15}, cement);
      }
    }
  }
  // Elevated railway and a moving train beyond the test site.
  box({50, 24, -1}, {138, 4, 1.6}, alloy);
  for (int i = -1; i < 9; i++)
    box({i * 14.f, 24, -8.6}, {1.7, 3, 15}, cement);
  for (int j = 0; j < 8; j++) {
    V o{125 - fmodf(t * 6, 160.f) + 8.3f * j, 24, .96};
    box(o, {8, 2.99, 2.42}, ceramic, .18);
    box(o - Y * 1.5, {7.54, .06, .92}, glass);
    box(o - Y * 1.5 - Z * .76, {7.96, .072, .18}, hazard);
  }
}
void stand(float x) {
  V o{x, 0, 0};
  box(o + Z * .036, {.57, .615, .07}, dark, .013);
  box(o + Z * .239, {.28, .285, .411}, alloy, .011);
  for (int i = 0; i < 3; i++)
    stripe(o + V{0, -.145f, .146f + i * .076f}, .235, .037, hazard);
  box(o + Z * .45, {.62, .581, .083}, slate, .012);
  box(o + Z * .496, {.614, .577, .009}, butter, .003);
}
Camera episode(float t) {
  sun = V{-.62, -.49, .53}.norm();
  focal = 1.28;
  bool cover = t >= 54, opening = t < 3.66,
       big = (t >= 27.98 && t < 44.81) || opening || cover;
  bool drive = t >= 44.81 && !cover;
  bool roll = drive && t < 47.69;
  bool ten = (t >= 10.75 && t < 20.67) || (t >= 23.68 && t < 27.98);
  float reach = 1, target = 1, h = 1.370f, rise = 0, pitch = 0, sag = 0,
        open = 0, lock = 0;
  float x = drive ? 99 * ease(t, 44.81, 47.69) : 0;
  V base{x, 0, 0};
  if(!coordsOnly) city(t, big || drive, drive);

  if (big) {
    target = 100;
    lock = opening || cover ? 1 : ease(t, 28.21, 29.94);
    reach = opening ? 16 + 83.66 * ease(t, -.69, 3.61)
            : cover ? 74.35f
                    : .35f + 99.65f * ease(t, 30.45, 36.81);
    sag = opening ? 6 * ease(t, 2.36, 3.76)
          : cover ? 0
                  : 7.84f * ease(t, 35.46, 39.74) +
                        .445f * sinf(6 * (t - 39.74)) *
                            bump(t, 39.74, 40, 40.5, 44);
    open = 1 - .78f * bump(t, 38.52, 38.99, 39.25, 40.17);
  } else if (drive || t < 10.75) {
    float q = drive ? t - 47.67f + 6.12f : t;
    target = drive ? 100 : 1;
    reach = .317f + .683f * ease(q, 6.11, 7.93) - .59f * ease(q, 9.49, 10.66);
    open = 1 - ease(q, 8.21, 8.71);
    rise = .347f * ease(q, 8.76, 9.44);
    // Approach above the handle, then drop vertically before closing.
    h += .114f * bump(q,6.88,7.12,7.96,8.20);
    h += rise;
  } else if (ten) {
    target = 10;
    reach = .42 + 9.58 * ease(t, 10.70, 14.24);
    open = 1 - ease(t, 14.34, 14.89);
    rise = .57 * ease(t, 15.01, 16.05);
    h += .114f * bump(t,13.54,13.79,14.24,14.41);
    h += rise;
    pitch = .052f * ease(t, 16.12, 18.41) +
            .002f * sinf(t * 10) * bump(t, 18.2, 18.67, 19.11, 20.65);
    if (t >= 23.68) {
      h = 1.64;
      pitch = 0;
    }
  } else {
    h = 1.64;
  }
  if(!coordsOnly) stand(target);
  int start = p.size();
  mount=base+Z*h;
  if(!coordsOnly){
    rover(base, t, h, lock, x, roll);
    arm(mount, reach, sag, open);
  }else tip=mount+V{reach,0,-sag};
  bool carried = !big && open < .001 && rise > 0;
  casepos = carried ? tip - Z * .48f : V{target, 0, .890f};
  if (t >= 20.67 && t < 27.98)
    casepos = tip - Z * .48f;
  if(!coordsOnly) package(casepos);
  rotateSince(start, base, pitch);
  anchor = base + V{.03, -.34, 0};
  tailfoot = base + turnY({-1.432, -.34, 0}, pitch);
  tip = base + turnY(tip - base, pitch);
  casepos = base + turnY(casepos - base, pitch);
  auto cam = [&](V v, float az, float el, float w, float blur = 1.7f) {
    return Camera{v, az, el, w, blur};
  };
  if (cover)
    return cam(tip - V{.38f, 0, .29f}, 1.20, .39, 1.67f, 1.28);
  if (t < 1.68)
    return cam(tip - V{.07, 0, .24}, .72f + .64f * ease(t, 0, 1.68),
               .26f + .24f * ease(t, 0, 1.68), 1.24f + 1.23f * t);
  if (opening) {
    focal = 1.03;
    return cam({72, 0, -2}, -1.03f + .6f * ease(t, 1.68, 3.66), .61,
               41 - 14 * ease(t, 1.68, 3.66), .43);
  }
  if (t < 4.99)
    return cam({-.967, -.056, 1.13}, .19f + .91f * ease(t, 3.66, 4.99), .117,
               .917 - .24 * ease(t, 3.66, 4.99), 4.15);
  if (t < 6.12)
    return cam({-1.1, -.42, .255}, -.36f + .56f * ease(t, 4.99, 6.12), .18,
               .745, 3);
  if (t < 7.86)
    return cam({-.031, 0, .99}, -.63 + .46 * ease(t, 6.12, 7.86), .235, 2.92,
               1.54);
  if (t < 9.52)
    return cam({1, 0, 1.07f + .295f * ease(t, 8.78, 9.48)},
               .65f - .72f * ease(t, 7.86, 9.52), .21, 1.04, 3.9);
  if (t < 10.75)
    return cam({.18f - .32f * ease(t, 9.52, 10.74), 0, 1.31}, .88, .172, 1.88,
               2.72);
  if (t < 12.9)
    return cam(tip - V{.21, 0, .23}, -.86f - .44f * ease(t, 10.75, 12.87), .201,
               1.51f + ease(t, 10.75, 12.9), 2.9);
  if (t < 14.5)
    return cam({5, 0, .91}, -.624 + .38 * ease(t, 12.9, 14.5), .479, 11.72,
               1.55);
  if (t < 16.56)
    return cam({10, 0, .965f + .525f * ease(t, 15, 16.19)},
               -.74 + .54 * ease(t, 14.5, 16.51), .19, 1.21, 2.88);
  if (t < 18.84)
    return cam({-1.392, -.345, .126}, -.51f + .43f * ease(t, 16.56, 18.84),
               .082, .704 - .32 * ease(t, 16.56, 18.84), 2.56);
  if (t < 20.67)
    return cam({-.45, 0, .89}, .23f + .61f * ease(t, 18.84, 20.67), .12, 2.32,
               2.11);
  if (t < 22.22)
    return cam({-.04, -.32, .215}, .47 - .31 * ease(t, 20.67, 22.22), .161,
               .85 + .39 * ease(t, 20.67, 22.22), 3);
  if (t < 23.68)
    return cam({.32, 0, .86}, .06, .211, 2.6 + .22 * ease(t, 22.22, 23.68));
  if (t < 27.98)
    return cam({4.46, 0, .89}, -.081 + .16 * ease(t, 23.68, 27.98), .212,
               14.65 - 1.21 * ease(t, 23.68, 27.98));
  if (t < 30.62)
    return cam({-1.408, -.343, .395}, -.76 + .66 * ease(t, 27.98, 30.62), .36,
               .672f - .19f * bump(t, 28.27, 29.34, 29.84, 30.61), 3.1);
  if (t < 32.91)
    return cam({reach - .32f, 0, 1.393}, -1.15f - .33f * ease(t, 30.62, 32.91),
               .18, 1.85f + 1.34f * ease(t, 30.62, 32.91), 1.63);
  if (t < 35.27) {
    focal = 1.01;
    return cam({51, 0, -1}, -1.231 + .29 * ease(t, 32.91, 35.27), .85,
               82.16 - 10 * ease(t, 32.91, 35.27), .72);
  }
  if (t < 37.4)
    return cam({97.87f + 1.53f * ease(t, 35.27, 36.7), 0, 1.04f - sag * .52f},
               -.53 + .78 * ease(t, 35.27, 37.4), .21, 3.17, 1.4);
  if (t < 39.75)
    return cam(tip - Z * .159, -.29 - .42 * ease(t, 37.4, 39.75),
               .38 - .55 * ease(t, 37.4, 39.75),
               1.78 + 1.48 * ease(t, 37.4, 39.75), 1.81);
  if (t < 41.39)
    return cam({99.48, 0, -2.56}, -.42f + .23f * ease(t, 39.75, 41.39), .05,
               7.98, 1.54);
  if (t < 44.81) {
    focal = 1.11;
    return cam({49, 0, -1.02}, -1.06 + .61 * ease(t, 41.39, 44.81), .075,
               104.76 - 2.1 * (t - 42), .66);
  }
  if (t < 46.1)
    return cam(base + V{-.85, -.38, .31}, .89 - .39 * ease(t, 44.81, 46.1), .14,
               1.43, 3.6);
  if (t < 47.73)
    return cam(base + V{-.67, 0, .52}, -1.61 + .85 * ease(t, 46.1, 47.73), .59,
               6.13 - 2.6 * ease(t, 46.1, 47.73));
  if (t < 49.83)
    return cam({99.12, 0, .935}, .64f - .62f * ease(t, 47.73, 49.83), .252,
               3.212f - .4f * ease(t, 47.73, 49.83));
  if (t < 51.38)
    return cam({100, 0, 1.03f + .31f * ease(t, 50.12, 51.21)},
               .38 - .54 * ease(t, 49.83, 51.38), .164, .976, 3.11);
  return cam({99.07f - .385f * ease(t, 51.38, 54), 0, 1.289},
             .82 + .24 * ease(t, 51.38, 54), .253,
             2.64f - 1.124f * ease(t, 51.38, 54), 2.68);
}
