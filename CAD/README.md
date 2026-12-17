# CAD and SolidWorks Guide

You do **not** need to run any code to use this in SolidWorks. The `.step` files in `CAD/` open in SolidWorks directly. The Python script is only needed if you want to change the model parametrically and export new files.

## What is in this repository

| Folder | File | What it is |
|---|---|---|
| `Report/` | `Thrust_Stand_and_KNSU_Burn_Rate_Report.docx` | The full report as a Word file with native Word equations, numbered sections and a table of contents |
| `Report/` | `Thrust_Stand_and_KNSU_Burn_Rate_Report.pdf` | The same report as a PDF |
| `CAD/` | `thrust_stand.step` | **The full stand assembly** (frame, motor, mounts, load cell, carriages, rods, transducers, cable, electronics holder) |
| `CAD/` | `load_cell_detail.step` | The forward stand mount, pusher, bar load cell and thrust mount on their own |
| `CAD/` | `electronics_holder.step` | The holder tray with the PCB and modules as placeholder blocks |
| `CAD/` | `holder_tray.step` | The holder tray alone, for editing |
| `CAD/` | `holder_tray_print.stl` | The holder tray alone, ready to slice and 3D print (PETG) |
| `Images/` | `01` to `04` `.png`, `electronics_holder.png` | Labelled overview, load-cell mounting, block diagram, PCB placement, holder render |
| `Source/` | `thrust_stand.py` | The parametric model (build123d Python) that generated every CAD file |

## 1. Opening the design in SolidWorks (no code needed)

1. Open SolidWorks and choose **File → Open**.
2. Set the file-type filter to **STEP AP203/AP214/AP242 (\*.step; \*.stp)** and select `CAD/thrust_stand.step`.
3. If SolidWorks asks how to open it:
   - With **3D Interconnect** turned on (the default in recent versions), the file opens directly as a linked assembly. To make it fully editable, right-click the top item in the FeatureManager tree and choose **Dissolve Feature** (or **Break Link**).
   - With 3D Interconnect off, the import dialog asks about the template. Choose an **Assembly** template in **millimetres (MMGS)** and accept.
4. SolidWorks builds an assembly with one part per component, named as in the table below. Save it as `thrust_stand.SLDASM`. SolidWorks asks where to save each part file; choose an empty folder.
5. Run **Import Diagnostics** on any part that shows a warning icon. It usually repairs small surface gaps automatically.

### Orientation

The model uses **Z up** and **X along the thrust axis**: the exhaust points to −X and thrust pushes +X onto the load cell. SolidWorks treats Y as up, so the stand appears with its base on the Front plane, as if lying on its back. The geometry is correct; only the view names differ, so the *Front* view shows the stand from above. If you want it standing upright in SolidWorks, create a new assembly, insert `thrust_stand.SLDASM` as a sub-assembly, and mate the bottom face of a rail to the **Top Plane** and the rail's long edge parallel to the **Front Plane**.

### Units

All dimensions are in **millimetres**. Check that the document units are MMGS under **Tools → Options → Document Properties → Units**.

## 2. Turning the imported parts into editable SolidWorks parts

A STEP file carries the geometry only, not the feature history, so the imported parts first appear as a single "Imported1" body with no sketches. There are two ways to make them editable:

- **FeatureWorks (recommended for the machined parts).** Open a part such as `forward_stand_mount`, right-click **Imported1** and choose **FeatureWorks → Recognize Features**. Use **Automatic** mode. SolidWorks rebuilds the extrudes and holes as normal features with editable dimensions. FeatureWorks is included in SolidWorks Professional and Premium; on Standard, use the next option.
- **Remodel from the dimensions.** Every machined part's dimensions are listed in the report (section 6.3, *Machined Components*). Sketch and extrude each part as a native SolidWorks part, then use **Replace Components** in the assembly to swap it in.

Purchased items (V-slot extrusions, V-wheels, the load cell, transducers, Pico 2, ESP32 and so on) are simplified placeholder shapes. Replace them with the vendors' own STEP models (from McMaster-Carr, OpenBuilds, Raspberry Pi, Espressif or the load-cell seller) using **Replace Components**.

### Parts in the assembly

| Part name | Description |
|---|---|
| `rail_1`, `rail_2`, `crossbar_1` to `crossbar_4` | 2020 V-slot frame |
| `motor_casing_and_forward_closure`, `nozzle_with_throat_insert` | Test motor (54 mm OD) |
| `forward_stand_mount` | 6061 plate on the forward closure, carries the pusher |
| `pusher_button_M16_hardened` | Dome-ended pusher that loads the cell's free end |
| `load_cell_100kg_bar` | 100 kg bar load cell (assumed 130 × 30 × 22 mm; **measure yours**) |
| `fixed_end_spacer` | 3 mm spacer under the cell's fixed end |
| `thrust_mount` | Gusseted 6061 upright and base foot |
| `aft_retainer_ring` | Aft plate that centres and retains the motor |
| `rod_quarter20_1` to `_4`, `nut_*` | 1/4-20 threaded rods and nuts |
| `carriage_1/2_saddle`, `carriage_1/2_clamp_strap`, `vwheel_*` | V-wheel carriages |
| `pressure_transducer_1` to `_3_with_grease_standoff` | Three transducers on radial standoffs |
| `eye_bolt_aft`, `eye_bolt_mount`, `steel_wire_rope_safety` | Safety cable |
| `electronics_holder` (sub-assembly) | Tray, PCB, Pico 2, ESP32-S3, ADS1115, HX711, boost converter, servo, terminals |

The holder model shows one ADS1115 block; the design in the report uses two (addresses 0x48 and 0x49), side by side in the analog zone.

## 3. Printing the electronics holder

Slice `CAD/holder_tray_print.stl` in your slicer (Cura, PrusaSlicer, OrcaSlicer). Use PETG, 0.2 mm layers, 4 walls and 25 % infill, printed floor-down with no supports. Then tap or heat-set M3 inserts into the four standoffs.

## 4. (Optional) Changing the model with the Python script

Only needed if you want to change a dimension (for example the load-cell size or the motor diameter) and regenerate every file automatically.

1. Install **uv** (a Python tool manager):
   - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Install the CAD tool: `uv tool install cad`
3. Start its server once per session: `cad server start`
4. Open a terminal in the `Source/` folder and build the model: `cad run thrust_stand.py`
   The first run downloads the CAD kernel (about 240 MB). Each model prints an `id:` and a `view:` link. Open the link in a browser to see the model in 3D.
5. Edit the numbers at the top of `thrust_stand.py`, for example:

   ```python
   AXIS_Z = 95.0                         # motor axis height above the frame (mm)
   MOTOR_OD, MOTOR_X0, MOTOR_X1 = 54.0, 180.0, 420.0   # casing OD, aft and forward ends
   LC_L, LC_W, LC_T = 130.0, 30.0, 22.0  # load cell length, width, thickness
   ```

   Run `cad run thrust_stand.py` again; the browser view updates.
6. Export new files, replacing `<id>` with the id that was printed:

   ```bash
   cad model export <id-of-thrust_stand> thrust_stand.step
   cad model export <id-of-holder_tray> holder_tray_print.stl
   ```

   Then re-open the new STEP file in SolidWorks as in section 1.

## 5. Before machining

- Measure the actual load cell (length, hole spacing, thread size) and update the thrust mount and the `LC_*` values.
- Confirm the motor casing OD and the forward-closure bolt pattern, and adjust the forward stand mount to match.
- Re-run the grain sizing in SRM Lab with the measured propellant density before ordering throat inserts.
