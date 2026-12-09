// Breakdance Turn Timer Enclosure
// Tailored for: Adafruit 5768, Grove WS2813 30-LED 1m, Adafruit 1190, Adafruit 1669, Adafruit 328
// Prints face-down with zero supports

part = "both"; // Options: "body", "lid", "both"

W = 140;
D = 106;
H = 72;
wall = 3.5;
lid_t = 3.0;
r = 5;

$fn = 64;

module rounded_box(w, d, h, rad) {
    hull() {
        for (x = [rad, w - rad], y = [rad, d - rad])
            translate([x, y, 0]) cylinder(r = rad, h = h);
    }
}

module main_body() {
    difference() {
        union() {
            difference() {
                rounded_box(W, D, H, r);
                translate([wall, wall, wall])
                    rounded_box(W - 2*wall, D - 2*wall, H, max(1, r - wall));
                translate([wall - 1, wall - 1, H - lid_t])
                    rounded_box(W - 2*wall + 2, D - 2*wall + 2, lid_t + 1, max(1, r - wall + 1));
            }
            for (x = [9, W - 9], y = [9, D - 9]) {
                translate([x, y, wall])
                    cylinder(d = 8, h = H - wall - lid_t);
            }
            // Adafruit 1669 Speaker M3 mounting bosses (24mm x 64mm at X=110, Y=53)
            for (dx = [-12, 12], dy = [-32, 32]) {
                translate([110 + dx, 53 + dy, wall])
                    cylinder(d = 7, h = 4);
            }
        }
        // Adafruit 1190 60mm Arcade Button mounting hole (24.5mm dia)
        translate([44, 62, -1])
            cylinder(d = 24.5, h = wall + 2);

        // Speaker grille slots
        for (dy = [-20 : 5 : 20]) {
            translate([110, 53 + dy, -1])
                hull() {
                    translate([-9, 0, 0]) cylinder(d = 2.6, h = wall + 2);
                    translate([9, 0, 0])  cylinder(d = 2.6, h = wall + 2);
                }
        }
        // Speaker boss pilot holes
        for (dx = [-12, 12], dy = [-32, 32]) {
            translate([110 + dx, 53 + dy, wall - 0.5])
                cylinder(d = 3.0, h = 5.5);
        }
        // Corner boss pilot holes
        for (x = [9, W - 9], y = [9, D - 9]) {
            translate([x, y, H - lid_t - 10])
                cylinder(d = 3.0, h = 12);
        }
        // USB-C cutout on left wall
        translate([-1, 25.9 - 6.5, H - lid_t - 12])
            cube([wall + 2, 13, 8]);

        // LED strip wire exit notch on top wall
        translate([70 - 4, D - wall - 1, H - lid_t - 6])
            cube([8, wall + 2, 6]);
    }
}

module back_lid() {
    tol = 0.4;
    lw = W - 2*wall + 2 - 2*tol;
    ld = D - 2*wall + 2 - 2*tol;

    difference() {
        union() {
            translate([wall - 1 + tol, wall - 1 + tol, 0])
                rounded_box(lw, ld, lid_t, max(1, r - wall + 1));

            translate([W, 0, 0]) mirror([1, 0, 0]) {
                // Adafruit 328 LiPo cradle (Y=9..80 to clear top keyholes)
                translate([70, 11, lid_t]) cube([2, 67, 6]);
                translate([125, 11, lid_t]) cube([2, 67, 6]);
                translate([70, 9, lid_t]) cube([57, 2, 6]);
                translate([70, 78, lid_t]) cube([57, 2, 6]);

                // Adafruit 5768 Prop-Maker Feather standoffs (45.72mm x 17.78mm)
                for (dx = [0, 45.72], dy = [0, 17.78]) {
                    translate([7.5 + dx, 17 + dy, lid_t])
                        cylinder(d = 5, h = 5);
                }
            }
        }
        // 4 corner M3 countersunk screw holes
        for (x = [9, W - 9], y = [9, D - 9]) {
            translate([x, y, -1]) cylinder(d = 3.4, h = lid_t + 2);
            translate([x, y, -0.1]) cylinder(d1 = 6.5, d2 = 3.4, h = 2.0);
        }
        // Feather standoff pilot holes (M2 screws)
        translate([W, 0, 0]) mirror([1, 0, 0]) {
            for (dx = [0, 45.72], dy = [0, 17.78]) {
                translate([7.5 + dx, 17 + dy, lid_t])
                    cylinder(d = 1.9, h = 6);
            }
        }
        // Two wall-mount keyhole slots (Y=86..95)
        for (kx = [35, 105]) {
            translate([kx, 86, -1]) {
                cylinder(d = 9, h = lid_t + 2);
                translate([0, 7, 0]) cylinder(d = 4.5, h = lid_t + 2);
                translate([-2.25, 0, 0]) cube([4.5, 7, lid_t + 2]);
            }
        }
    }
}

if (part == "body") {
    main_body();
} else if (part == "lid") {
    back_lid();
} else {
    main_body();
    translate([W + 15, 0, 0]) back_lid();
}
