# UT Austin master's report — working draft

Compile main.tex with pdfLaTeX. In Overleaf, choose New Project → Upload Project and select the source ZIP.

## Before the December 4 submission

1. The PDF committee page lists Fangzhou Xia (Supervisor) and Shayan Byrappa. The Graduate Catalog lists the degree as Master of Science in Engineering (MSE).
2. If available, add the specimen identifiers and independently measured widths and floor depths for the November 11 trench scans. The analysis in Chapter 2 uses an internal floor reference and reports apparent dimensions.
3. If available, add a synchronized Run B log (X and Z positions, selected outputs, amplitude, setpoint, status and gains). Plot calibrated X(Z) only when the positions and lock interval can be validated. Keep Run A and Run B distinct.
4. Replace the provisional Pt-on-AR5T photograph when the original higher-resolution image is available. Keep the Multi75GD-G and AR5T-NCHR fabrication trials distinct from the scan-down control experiments on an unmodified AR5T-NCHR.
5. Add the SMM as-built schematic or board photograph and any results completed before reporting. Wire bonding and impedance matching are currently in progress.

UT Austin recommends emailing GradStudentSvcs@austin.utexas.edu for a format check before uploading. For Fall 2026, upload the final single PDF to the [Texas Digital Library](https://utexas-etd.tdl.org/) before submitting the separate Master's Committee Approval form through the Graduate Student Submission Portal. All committee members must sign the same form. Both are due by 3 p.m. Central on Friday, December 4, 2026. See [Master's Student Deadlines](https://graduate.utexas.edu/navigating/graduation/deadlines/masters) for the current links and instructions.

## Figure provenance

- Trench overview and edge zoom: tapping-mode results panel from the lab research poster, with original labels and callout.
- November 11 trench access: scan 1 and scan 2 come from 2026-11-11_1.nhf and 2026-11-11_2.nhf, respectively, acquired in dynamic mode in air with an AR5T-NCHR probe (Nanosurf Studio 18.15). The calibrated forward and reverse Topography arrays were reshaped to 200 by 200 in the stored bottom-left raster order. Position X and Y readbacks confirm that the fast axis spans approximately 25 µm and the slow axis 80 µm. Cuts A and B are rows 20 and 193 (zero-based) of scan 1. Both full maps use the same [Gwyddion Gold gradient](https://sources.debian.org/src/gwyddion/2.67-1/data/gradients/Gold) and color limits after subtracting the top-surface reference. The curves use native samples without smoothing.
- Probe-motion sequence: presentation diagrams cropped to their motion panels. Panel (d) is the left-hand illustration from the supplied “SW Imaging: Wall Engagement and Torsional Imaging” slide (slide 19). The diagrams are illustrative.
- Sidewall control architecture: left-hand schematic from the supplied “Main Scope and System Overview” slide (slide 13).
- Torsional sweep: supplied AR5T-NCHR frequency-sweep image.
- Fixed-height control figure: original analyzer record used in the November 11 draft (11.csv, one 601-sample recording). The time axis is the original export axis.
- Scan-down traces: original chart crops from the left and middle records in slide 4 of the November 18 update. Axes and histories have not been shifted or reconstructed.
- Wall SEM views: supplied DeepTrenchSidewallDimension TIFF images, re-encoded as PNG without image enhancement.
- Pt-modified probes: original Multi75GD-G side-view SEM TIFF and the supplied November 17 AR5T-NCHR instrument photograph (`IMG_6295.jpg`). The AR5T-NCHR panel is a perspective-corrected crop to the full microscope viewport, including the original blue metadata strip and 1 µm scale bar. The viewport and scale bar were transformed together. The purple mouse cursor was removed from a small background region using adjacent background pixels. The probe, crosshair, and original scale bar were left intact.

The trench metrics for every stored line and the data behind the two plotted cuts are in `analysis/`. To recreate them and the figure, run `python analysis/analyze_trenches.py /path/to/original/nhf/files` with h5py, NumPy, and Matplotlib installed.
