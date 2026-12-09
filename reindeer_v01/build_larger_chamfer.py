"""Rebuild the larger root chamfer for Reindeer revision 04."""
import build_chamfered_relief as build


if __name__ == "__main__":
    build.RELEASE = build.ROOT / "releases/04-larger-chamfer"
    build.REVISION = "04"
    build.CHAMFER = 0.35
    build.CHAMFER_HEIGHT = 0.70
    build.main()
