# Solid Rocket Motor Thrust Stand

> Horizontal static-test thrust stand with thrust and chamber-pressure data acquisition, designed for the KNSU burning-rate characterization campaign.

![Thrust stand overview](Images/01_overview_labeled.png)

📄 **Design report:** [PDF](Report/Thrust_Stand_and_KNSU_Burn_Rate_Report.pdf) · [Word](Report/Thrust_Stand_and_KNSU_Burn_Rate_Report.docx)  
🧩 **CAD:** [STEP assembly](CAD/thrust_stand.step) · [SolidWorks guide](CAD/README.md)

## Overview

A static-test stand for small solid rocket motors. It measures thrust and chamber pressure during a firing so that the propellant's burning-rate law

$$r = a\,P_c^{\,n}$$

can be characterized from a series of firings at different chamber pressures.

The project covers:

- **Mechanical design** of a horizontal sled stand with a bar load cell
- **Data acquisition and firing electronics** with remote arming over Wi-Fi
- **Test-campaign design:** test-grain sizing, choice of pressure levels and the statistics for estimating *a* and *n*
- **Design report** answering the key technical questions, with references

## Mechanical design

- **Frame:** 760 × 140 mm frame of 2020 V-slot aluminium extrusion
- **Layout:** horizontal, so the motor's changing weight does not enter the thrust reading
- **Carriage:** the motor rides on two V-wheel carriages, so the load cell carries axial thrust only
- **Load cell:** 100 kg bar (shear-beam) load cell mounted vertically. Its upper end is bolted to the thrust mount and its lower end takes the thrust through a dome-ended pusher button on the forward motor mount
- **Electronics holder:** 3D-printed tray on the rails, in front of the thrust mount and shielded from the exhaust
- **Calibration:** in situ with the motor mounted, using known weights over a pulley in loading and unloading sequences. The hysteresis measures the carriage friction error

![Load cell mounting](Images/02_load_cell_mounting.png)

**Thrust load path (+X):** forward closure → forward motor mount → pusher button → load cell → thrust mount → frame

## Instrumentation and electronics

| Function | Hardware |
|---|---|
| Data acquisition and firing control | Raspberry Pi Pico 2 (the only board that can fire) |
| Wireless link to the laptop | ESP32-S3 Wi-Fi bridge (relays commands over UART) |
| Thrust | 100 kg load cell + HX711 |
| Chamber pressure | 3 × 0–15 MPa 4–20 mA transducers, read by 2 × ADS1115 for 500+ samples/s |
| Logging | microSD |

![Electronics block diagram](Images/03_electronics_block_diagram.png)

<p align="center"><img src="Images/04_pcb_placement.png" width="48%" alt="PCB placement"> <img src="Images/electronics_holder.png" width="48%" alt="Electronics holder"></p>

Pressure is measured through taps in the phenolic liner. The taps, the ports and the transducer inlets are packed with silicone grease, which transmits the pressure but keeps the hot gas away from the sensor.

### Firing safety interlocks

Firing requires **all** of the following, in order:

1. Physical key switch **ON** (the key stays with the test lead)
2. Arming servo in the **ARM** position, confirmed by a microswitch
3. Igniter **continuity OK**
4. **Fire command** from the laptop over Wi-Fi
5. **10 s countdown** with a buzzer

A lost Wi-Fi heartbeat (more than 1 s) returns the servo to **SAFE**.

## Burning-rate test campaign

- **Test grain:** a single BATES segment, sized for the lowest-pressure firing, over a 1.5–9.5 MPa test range
- **Test plan:** five pressure levels spaced evenly in ln *P*, with two firings at each level, giving *n* to about ±0.04 while still detecting a bend in the burn-rate curve
- **Steady conditions:** the chamber settles about 1000× faster than the burn lasts, so the pressure during the firing is quasi-steady

## Repository structure

```
thrust-stand/
├── Report/
│   ├── Thrust_Stand_and_KNSU_Burn_Rate_Report.pdf    # Design report
│   └── Thrust_Stand_and_KNSU_Burn_Rate_Report.docx   # Editable Word version (native equations)
├── CAD/
│   ├── thrust_stand.step          # Full stand assembly
│   ├── load_cell_detail.step      # Forward mount, pusher, load cell, thrust mount
│   ├── electronics_holder.step    # Holder tray with PCB and modules
│   ├── holder_tray.step           # Holder tray alone
│   ├── holder_tray_print.stl      # Ready-to-print tray (PETG)
│   └── README.md                  # SolidWorks import and editing guide
├── Images/                        # Overview, load-cell mounting, block diagram, PCB placement, holder
└── Source/
    └── thrust_stand.py            # Parametric build123d model that generates every CAD file
```

## Opening the CAD in SolidWorks

No code is needed:

1. **File → Open**, set the file type to **STEP**, and open `CAD/thrust_stand.step`.
2. It opens as an assembly with every part named. Save it as `.SLDASM`.

The model uses **Z up** with **X along the thrust axis**. SolidWorks uses Y up, so the stand first appears lying on its back. The geometry is correct. See the [CAD and SolidWorks guide](CAD/README.md) for making the parts editable and standing the model upright.

To change a dimension (for example the load cell size) and regenerate every file, edit the parameters at the top of `Source/thrust_stand.py` and rebuild it.

## Status and next steps

- [x] Stand concept and CAD model
- [x] Electronics architecture, pin map and PCB placement
- [x] Test-grain sizing and test plan
- [ ] KiCad schematic and PCB layout
- [ ] Manufacture and in-situ calibration
- [ ] Firings and burn-rate results

## Results

_Calibration data and thrust/pressure curves will be added here._



