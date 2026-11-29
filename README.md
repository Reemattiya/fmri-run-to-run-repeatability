# fmri-run-to-run-repeatability
Python workflow for comparing within-person and between-person spatial similarity of fMRI activation maps across repeated language-task runs. Using IBC data language processing sentence vs jabberwocky
# Run-to-run repeatability of language-task fMRI activation maps

This Python workflow was developed as a follow-up to my MSc dissertation
in Advanced Neuroimaging at University College London.

The analysis compares Sentence > Jabberwocky activation maps from two runs
per participant in the Individual Brain Charting (IBC) RSVP Language dataset.
It calculates Pearson spatial correlations across a shared voxel mask and
compares within-person similarity with average between-person similarity.

In all six participants examined, the two maps from the same person were
more similar to each other than to other participants' maps on average.
This was an exploratory analysis of run-to-run repeatability.
