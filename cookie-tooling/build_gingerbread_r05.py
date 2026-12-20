"""Increase eye clearance and icing wave amplitude for revision 05."""
from functools import partial

from build_gingerbread_r03 import ROOT, main
from build_gingerbread_r04 import OUT as PREVIOUS, revise_faces

OUT = ROOT / "releases/05-larger-gap-and-waves"

if __name__ == "__main__":
    revise = partial(revise_faces, gap_target=1.25, cuff_amplitude=1.10, ankle_amplitude=1.10)
    main(out=OUT, previous=PREVIOUS, revise_faces=revise, revisions=("Revision 04", "Revision 05"))
