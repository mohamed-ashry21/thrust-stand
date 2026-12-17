"""Horizontal thrust stand: 2020 V-slot frame, bar load cell, KNSU test motor.
X = thrust axis (exhaust toward -X, thrust pushes +X onto the load cell). Z up. mm.
Motor axis at y=0, z=AXIS_Z."""
import math
import build123d as bd
from cad import model

AXIS_Z = 95.0
MOTOR_OD, MOTOR_X0, MOTOR_X1 = 54.0, 180.0, 420.0
RAIL_Y, RAIL_L = 60.0, 760.0
ROD_R = 42.0
LC_L, LC_W, LC_T = 130.0, 30.0, 22.0       # 100 kg bar load cell (verify!)
FSM_T = 12.0                                # forward stand mount thickness
PUSH_L = 14.0                               # pusher button length
LC_X0 = MOTOR_X1 + FSM_T + PUSH_L           # load-cell rear face
SPACER = 3.0
BRK_X0 = LC_X0 + LC_T + SPACER              # bracket rear face
BRK_T = 12.0

ALU = "#b8bec6"; DARK = "#3b3f45"; STEEL = "#8e959c"; RED = "#b3261e"
PHEN = "#6b4a2b"; BLUE = "#2f5d8a"; GREEN = "#1f6b3a"; YEL = "#d4a017"


def vslot(length, axis="X"):
    sk = bd.Rectangle(20, 20)
    for ang in (0, 90, 180, 270):
        sk -= bd.Rot(0, 0, ang) * bd.Pos(10 - 3, 0) * bd.Rectangle(6.5, 6.2)
    sk -= bd.Circle(2.1)
    p = bd.extrude(sk, length)  # along +Z
    if axis == "X":
        p = bd.Rot(0, 90, 0) * p
    elif axis == "Y":
        p = bd.Rot(-90, 0, 0) * p
    return p


def lab(shape, name, color):
    shape.label = name
    shape.color = color
    return shape


def xcyl(r, x0, x1, y=0.0, z=AXIS_Z):
    return bd.Pos(x0, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, x1 - x0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def frame():
    parts = []
    for i, y in enumerate((-RAIL_Y, RAIL_Y)):
        parts.append(lab(bd.Pos(0, y, 10) * vslot(RAIL_L, "X"), f"rail_{i+1}", DARK))
    for i, x in enumerate((10.0, BRK_X0 + 10.0, RAIL_L - 105.0, RAIL_L - 10.0)):
        parts.append(lab(bd.Pos(x, -RAIL_Y + 10, 10) * vslot(2 * RAIL_Y - 20, "Y"), f"crossbar_{i+1}", DARK))
    return parts


def motor():
    parts = []
    case = xcyl(MOTOR_OD / 2, MOTOR_X0, MOTOR_X1) - xcyl(MOTOR_OD / 2 - 4, MOTOR_X0 - 1, MOTOR_X1 - 20)
    parts.append(lab(case, "motor_casing_and_forward_closure", "#d9dde2"))
    nozzle = xcyl(MOTOR_OD / 2 - 4, MOTOR_X0 - 30, MOTOR_X0)
    cone = bd.Pos(MOTOR_X0 - 30, 0, AXIS_Z) * bd.Rot(0, -90, 0) * bd.Cone(MOTOR_OD / 2 - 4, 17, 40,
                                                                              align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    noz = (nozzle + cone) - xcyl(5, MOTOR_X0 - 80, MOTOR_X0 + 1)
    parts.append(lab(noz, "nozzle_with_throat_insert", "#5a5f66"))
    return parts


def rod_positions():
    return [(ROD_R * math.cos(math.radians(a)), ROD_R * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]


def plate_yz(x0, t, w, h, name, color, holes=True, bore=0.0):
    p = bd.Pos(x0 + t / 2, 0, AXIS_Z) * bd.Box(t, w, h)
    if holes:
        for (y, z) in rod_positions():
            p -= xcyl(3.4, x0 - 1, x0 + t + 1, y, AXIS_Z + z)
    if bore:
        p -= xcyl(bore / 2, x0 - 1, x0 + t + 1)
    return lab(p, name, color)


def fsm_and_rods():
    parts = []
    # Forward stand mount: 6061 plate bolted to forward closure, carries the pusher
    fsm = plate_yz(MOTOR_X1, FSM_T, 100, 100, "forward_stand_mount", ALU)
    parts.append(fsm)
    push = xcyl(8, MOTOR_X1 + FSM_T, LC_X0 - 5) + bd.Pos(LC_X0 - 5, 0, AXIS_Z) * bd.Sphere(5)
    parts.append(lab(push, "pusher_button_M16_hardened", STEEL))
    # Aft retainer ring
    parts.append(plate_yz(MOTOR_X0 - 12, 12, 100, 100, "aft_retainer_ring", ALU, bore=MOTOR_OD - 6))
    # 4x 1/4-20 threaded rods + nuts
    for i, (y, z) in enumerate(rod_positions()):
        parts.append(lab(xcyl(3.175, MOTOR_X0 - 30, MOTOR_X1 + FSM_T + 8, y, AXIS_Z + z), f"rod_quarter20_{i+1}", STEEL))
        for j, x in enumerate((MOTOR_X0 - 12 - 6, MOTOR_X1 + FSM_T)):
            nut = bd.Pos(x, y, AXIS_Z + z) * bd.Rot(0, 90, 0) * bd.extrude(bd.RegularPolygon(5.6, 6), 5.5)
            parts.append(lab(nut, f"nut_{i+1}_{j+1}", STEEL))
    return parts


def transducers():
    parts = []
    xc = MOTOR_X1 - 10
    for i, ang in enumerate((90, 0, 180)):
        body = bd.Cylinder(11, 55, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        body = bd.Pos(0, 0, 0) * body
        hexp = bd.extrude(bd.RegularPolygon(12, 6), 10)
        sens = bd.Pos(0, 0, 28) * (body + hexp)          # hex at standoff
        stand = bd.Cylinder(4, 28, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        t = (stand + sens)
        # point along +Z then rotate about X to the angle in YZ plane
        rot = bd.Rot(-(90 - ang) if ang != 90 else 0, 0, 0) if False else None
        a = math.radians(ang)
        # direction (y,z) = (cos a, sin a); rotate +Z to it: rotation about X by -(90-ang)?
        t = bd.Rot(ang - 90, 0, 0) * t
        t = bd.Pos(xc, 0, AXIS_Z) * bd.Pos(0, (MOTOR_OD / 2) * math.cos(a), (MOTOR_OD / 2) * math.sin(a)) * t
        parts.append(lab(t, f"pressure_transducer_{i+1}_with_grease_standoff", YEL))
    return parts


def load_cell_and_bracket():
    parts = []
    # bar load cell, long axis vertical; free end at bottom on motor axis, fixed end on top
    z_free = AXIS_Z
    z0 = z_free - 22.5
    cell = bd.Pos(LC_X0 + LC_T / 2, 0, z0 + LC_L / 2) * bd.Box(LC_T, LC_W, LC_L)
    cell -= bd.Pos(LC_X0 + LC_T / 2, 0, z0 + LC_L / 2) * bd.Box(LC_T + 2, 14, 18)  # gauge window
    for dz in (15, 30, LC_L - 15, LC_L - 30):
        cell -= xcyl(3, LC_X0 - 1, LC_X0 + LC_T + 1, 0, z0 + dz)
    parts.append(lab(cell, "load_cell_100kg_bar", "#c9ccd1"))
    # spacer at fixed (top) end
    parts.append(lab(bd.Pos(LC_X0 + LC_T + SPACER / 2, 0, z0 + LC_L - 22.5) * bd.Box(SPACER, LC_W, 30), "fixed_end_spacer", STEEL))
    # Thrust mount: upright plate + base foot + 2 gussets, bolted to crossbar 2
    top = z0 + LC_L + 15
    up = bd.Pos(BRK_X0 + BRK_T / 2, 0, (20 + top) / 2) * bd.Box(BRK_T, 80, top - 20)
    foot = bd.Pos(BRK_X0 + 30, 0, 26) * bd.Box(60, 2 * RAIL_Y + 20, 12)
    gus = []
    for y in (-34, 34):
        g = bd.Pos(BRK_X0 + BRK_T, y, 32) * bd.extrude(bd.Polygon((0, 0), (45, 0), (0, 90), align=None), 8)
        g = bd.Pos(0, 0, 0) * g
        gus.append(bd.Pos(BRK_X0 + BRK_T, y - 4, 32) * bd.Rot(90, 0, 0) * bd.extrude(bd.Polygon((0, 0), (45, 0), (0, 90), align=None), -8))
    brk = up + foot
    for g in gus:
        brk += g
    for dz in (LC_L - 15, LC_L - 30):
        brk -= xcyl(3.3, BRK_X0 - 1, BRK_X0 + BRK_T + 1, 0, z0 + dz)
    parts.append(lab(brk, "thrust_mount", ALU))
    return parts


def carriages():
    parts = []
    for i, xc in enumerate((250.0, 365.0)):
        plate = bd.Pos(xc, 0, 47) * bd.Box(70, 2 * RAIL_Y + 50, 6)
        saddle = bd.Pos(xc, 0, (50 + AXIS_Z) / 2) * bd.Box(40, 80, AXIS_Z - 50)
        saddle -= xcyl(MOTOR_OD / 2 + 0.5, xc - 30, xc + 30)
        strap = (xcyl(MOTOR_OD / 2 + 6, xc - 8, xc + 8) - xcyl(MOTOR_OD / 2 + 0.5, xc - 9, xc + 9)) \
            - bd.Pos(xc, 0, AXIS_Z - 50) * bd.Box(30, 100, 100)
        parts.append(lab(plate + saddle, f"carriage_{i+1}_saddle", ALU))
        parts.append(lab(strap, f"carriage_{i+1}_clamp_strap", STEEL))
        for j, (dx, y) in enumerate([(-22, -RAIL_Y - 22), (22, -RAIL_Y - 22), (-22, RAIL_Y + 22), (22, RAIL_Y + 22)]):
            w = bd.Pos(xc + dx, y, 10) * bd.Cylinder(12, 11)
            ax = bd.Pos(xc + dx, y, 27) * bd.Cylinder(2.5, 34)
            parts.append(lab(w + ax, f"vwheel_{i+1}_{j+1}", "#1c1c1c"))
    return parts


def safety_cable():
    parts = []
    eye_a = bd.Vector(MOTOR_X0 - 6, 0, AXIS_Z + 50 + 6)
    eye_b = bd.Vector(BRK_X0 + BRK_T / 2, 0, AXIS_Z - 22.5 + LC_L + 15 + 6)
    for nm, e, x in (("eye_bolt_aft", eye_a, MOTOR_X0 - 6), ("eye_bolt_mount", eye_b, BRK_X0 + BRK_T / 2)):
        parts.append(lab(bd.Pos(e) * bd.Rot(90, 0, 0) * bd.Torus(6, 1.5), nm, STEEL))
    path = bd.Line(eye_a + (0, 0, 6), eye_b + (0, 0, 6))
    prof = bd.Plane(origin=path @ 0, z_dir=path % 0) * bd.Circle(1.6)
    cable = bd.sweep(prof, path)
    parts.append(lab(cable, "steel_wire_rope_safety", "#555a60"))
    return parts


@model
def electronics_holder():
    """Open tray that carries the DAQ PCB + modules; lid omitted for view."""
    L, W, H, t = 170.0, 120.0, 45.0, 3.0
    tray = bd.Box(L, W, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    tray -= bd.Pos(0, 0, t) * bd.Box(L - 2 * t, W - 2 * t, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    # cable glands / connector cut-outs on +X wall
    for y in (-40, -15, 10, 35):
        tray -= bd.Pos(L / 2, y, 22) * bd.Rot(0, 90, 0) * bd.Cylinder(6.5, 10)
    # 2020 mounting tabs (M5) on -Y side
    # M5 floor holes on 120 mm pitch: bolt straight onto the two rails (T-nuts)
    for x in (-60, 60):
        for y in (-40, 40):
            tray -= bd.Pos(x, y, 0) * bd.Cylinder(2.7, 20)
    parts = [lab(tray, "holder_tray_PETG", "#30343a")]
    pcb_z = t + 8
    for (x, y) in ((-76, -51), (76, -51), (-76, 51), (76, 51)):
        parts.append(lab(bd.Pos(x, y, t) * bd.Cylinder(3, 8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), f"standoff_{x}_{y}", "#c8a24a"))
    parts.append(lab(bd.Pos(0, 0, pcb_z) * bd.Box(160, 110, 1.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), "main_pcb", GREEN))
    z = pcb_z + 1.6
    mods = [
        ("pico2", (-45, 25), (51, 21, 4), "#2a8a3e"),
        ("esp32_s3_n16r8", (-45, -22), (69, 28, 5), "#1d1d1d"),
        ("ads1115_16bit_adc", (30, 30), (28, 18, 3), "#1f4fa0"),
        ("hx711_amplifier", (30, 5), (34, 21, 3), "#2a6b2a"),
        ("boost_12v_to_24v", (40, -28), (44, 26, 12), "#1f4fa0"),
        ("arming_relay_mosfet", (-5, -45), (20, 15, 8), "#202020"),
    ]
    for nm, (x, y), (a, b, c), col in mods:
        parts.append(lab(bd.Pos(x, y, z) * bd.Box(a, b, c, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), nm, col))
    # 250 ohm shunts
    for k in range(3):
        parts.append(lab(bd.Pos(5 + k * 6, 48, z + 1.5) * bd.Rot(90, 0, 0) * bd.Cylinder(1.2, 6), f"shunt_250R_{k+1}", "#8fb8de"))
    # terminal blocks along +X edge
    for k, y in enumerate((-40, -15, 10, 35)):
        parts.append(lab(bd.Pos(70, y, z) * bd.Box(10, 20, 10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), f"terminal_{k+1}", "#2f6fbf"))
    # servo arming switch
    parts.append(lab(bd.Pos(0, 5, z) * bd.Box(23, 12, 22, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), "arming_servo_SG90", "#2b6cb0"))
    parts.append(lab(bd.Pos(0, -12, z) * bd.Box(12, 8, 10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)), "arming_microswitch", RED))
    return bd.Compound(children=parts, label="electronics_holder")


@model
def holder_tray():
    """The printable tray alone (for STL / 3D printing)."""
    tray = [c for c in electronics_holder().shape.children if c.label == "holder_tray_PETG"][0]
    return tray


@model
def load_cell_detail():
    """Forward stand mount, pusher, bar load cell and thrust mount only."""
    keep = ("forward_stand_mount", "pusher", "load_cell", "fixed_end_spacer", "thrust_mount")
    parts = [p for p in fsm_and_rods() + load_cell_and_bracket() if p.label.startswith(keep) or (p.label.startswith("nut_") and p.label.endswith("_2"))]
    return bd.Compound(children=parts, label="load_cell_detail")


@model
def thrust_stand():
    parts = frame() + motor() + fsm_and_rods() + transducers() + load_cell_and_bracket() + carriages() + safety_cable()
    eh = electronics_holder().shape
    eh = bd.Pos(RAIL_L - 105, 0, 20) * bd.Rot(0, 0, 90) * eh
    eh.label = "electronics_holder"
    parts.append(eh)
    return bd.Compound(children=parts, label="thrust_stand")


if __name__ == "__main__":
    electronics_holder()
    holder_tray()
    load_cell_detail()
    thrust_stand()
