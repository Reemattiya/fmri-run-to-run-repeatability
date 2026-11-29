## 1. Import the tools we need.
## Path finds the files, NiBabel opens the maps, NumPy calculates
## the correlations, and Matplotlib draws the heatmap.
from pathlib import Path

import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np


## 2. Tell Python which files belong to each participant.
## The first file is Run 00 (heatmap row).
## The second file is Run 01 (heatmap column).
project = Path(__file__).resolve().parent

files = {
    
}
participants = list(files)


## 3. Open the maps and check that their voxel grids match.
## Shape gives the number of voxels along each axis.
## The affine gives their spatial coordinates.
## Both must match so we can compare values at the same locations.
reference = nib.load(project / files["sub-05"][0])
run_00 = {}
run_01 = {}

for person in participants:
    path_00, path_01 = files[person]
    image_00 = nib.load(project / path_00)
    image_01 = nib.load(project / path_01)

    for image in (image_00, image_01):
        if image.shape != reference.shape or not np.allclose(
            image.affine, reference.affine
        ):
            raise ValueError(f"Voxel grids do not match for {person}.")

    run_00[person] = image_00.get_fdata()
    run_01[person] = image_01.get_fdata()


## 4. Choose one set of voxel locations for all comparisons.
## Start with all locations selected. Keep a location only if
## its Z-value is finite and nonzero in every map.
## This gives every correlation the same set of voxels.
mask = np.ones(reference.shape, dtype=bool)

for person in participants:
    for values in (run_00[person], run_01[person]):
        mask = mask & np.isfinite(values) & (values != 0)

print("Shared voxels:", mask.sum())


## 5. Calculate Pearson's r one square at a time.
## Pick a Run 00 map for the row and a Run 01 map for the column.
## [mask] takes Z-values from the same locations in both maps.
## [0, 1] picks the correlation between the two sets of values.
n = len(participants)
similarity = np.zeros((n, n))

for row, person_00 in enumerate(participants):
    for col, person_01 in enumerate(participants):
        x = run_00[person_00][mask]
        y = run_01[person_01][mask]
        similarity[row, col] = np.corrcoef(x, y)[0, 1]


## 6. Compare each person's own repeat with their average match to others.
## The diagonal is the same person. Remove that square from the row
## before averaging the other five. A positive difference means
## their own repeat was more similar than the other-person average.
for row, person in enumerate(participants):
    own = similarity[row, row]
    others = np.delete(similarity[row], row)
    other_mean = others.mean()
    difference = own - other_mean

    print(
        f"{person} | own: {own:.4f} | "
        f"others' mean: {other_mean:.4f} | difference: {difference:+.4f}"
    )


## 7. Draw the heatmap so we can see all the comparisons together.
## The colour scale has equal limits on either side of zero.
## Red shows positive r, white shows near-zero r, and blue shows negative r.
fig, ax = plt.subplots(figsize=(8, 7))
limit = np.max(np.abs(similarity))
heatmap = ax.imshow(similarity, cmap="RdBu_r", vmin=-limit, vmax=limit)

ax.set_xticks(range(n), labels=participants)
ax.set_yticks(range(n), labels=participants)
ax.set_xlabel("Run 01 participant")
ax.set_ylabel("Run 00 participant")
ax.set_title("Sentence > Jabberwocky map similarity")

## Write the exact r in each square so we can read small differences.
for row in range(n):
    for col in range(n):
        r = similarity[row, col]
        color = "white" if abs(r) > 0.65 * limit else "black"
        ax.text(col, row, f"{r:.3f}", ha="center", va="center", color=color)

fig.colorbar(heatmap, ax=ax, label="Spatial Pearson r")
fig.tight_layout()
fig.savefig(project / "rsvp_similarity_simple.png", dpi=200)
plt.show()