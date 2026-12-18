# Tolerance Test Coupon (v01)

**Purpose:** find the right clearances on the lab's Bambu printers before printing real parts.
The basket and other modules slot together, so the fit values in
[`printed_parts.md`](../../../docs/design/mechanical/printed_parts.md#fits) must come from
our own printers and filaments.

Print **one set in PLA** and **one set in PETG**, each on a printer loaded with that filament. Both were done on 4 Nov (results below).

## Parts

| File | What it tests | Size (mm) |
|---|---|---|
| `coupon_hole_plate_v01.stl` | Top row: 5 holes for the 8 mm peg, gap per side 0.05 / 0.10 / 0.15 / 0.20 / 0.30 mm (hole diameters 8.1–8.6). Bottom row: 4 M4 bolt holes, 4.2 / 4.3 / 4.4 / 4.5 mm | 90 × 40 × 4.6 |
| `coupon_peg_v01.stl` | 8.0 mm peg, chamfered at both ends. **Print 2** | 8 × 8 × 14 |
| `coupon_dovetail_block_v01.stl` | 3 dovetail channels, gap per side 0.15 / 0.25 / 0.35 mm | 70 × 20 × 12.6 |
| `coupon_dovetail_key_v01.stl` | Dovetail key (10 mm top, 14 mm base, 6 mm deep), the profile to use for the basket rail | 14 × 30 × 9 |

**Reading the marks:** raised dots show the number of each hole or channel. 1 dot is the
smallest gap. The dovetail dots sit just to the right of their channel.

`make_coupon.py` regenerates the files if a size needs changing. It needs
`pip install manifold3d trimesh`.

## Printing

1. In Bambu Studio, import all four STL files and add a second copy of the peg.
2. Press **Arrange** (A).
3. Leave the orientation as modelled: everything lies flat, the pegs stand upright, the
   channels face up and the key lies on its wide face.
4. Use these settings:

   | Setting | Value |
   |---|---|
   | Process | 0.20 mm Standard |
   | Walls | 3 |
   | Infill | 15 % |
   | Supports | Off |

5. Slice. Bambu Studio shows the time and filament estimate.
6. Export the sliced file and print it (see [`../README.md`](../README.md)).

## Testing

| Test | How | Result to record |
|---|---|---|
| Peg | Push a peg into each hole by hand | **Sliding fit:** the tightest hole the peg slides into freely. **Locating fit:** the tightest one with no wobble that still goes in by hand. **Press fit:** the one that needs a firm push |
| M4 holes | Push an M4 bolt through each hole | The smallest hole the bolt passes through freely |
| Dovetail | Slide the key through each channel from the end | **Sliding fit:** smooth, with little sideways wobble. **Locating fit:** tight, but still goes in by hand |

Leave the parts to cool fully before testing. Check that nothing is stuck to the edges
(elephant's foot) on the first layer.

## Results

| Date | Printer | Filament | Sliding (peg) | Locating (peg) | Press (peg) | M4 hole | Dovetail sliding | Dovetail locating | By |
|---|---|---|---|---|---|---|---|---|---|
| 4 Nov | P2S | Bambu PLA Basic | 0.15 mm (3 dots: easy slot) | 0.10 mm (2 dots: slight scrape, but falls out if the plate is shaken) | 0.05 mm (1 dot: tight, goes in with force) | 4.2 mm (1 dot: goes in easily) | 0.15 mm (1 dot: best fit; 2 and 3 loose) | Not tested (tighter than 0.15 mm) | Leyla |
| 4 Nov | P2S (not printer 9; spool set to Bambu PETG Basic) | Bambu PETG | 0.15 mm (3 dots: a tiny bit snugger and smoother than PLA) | 0.10 mm (2 dots: snugger than PLA) | 0.05 mm (1 dot: needs force) | ≈4.2 mm (same as PLA) | ≈0.15 mm (same as PLA) | — | Leyla |

After testing, copy the chosen values into the **Fits** table in `printed_parts.md` and use
them for every part.
