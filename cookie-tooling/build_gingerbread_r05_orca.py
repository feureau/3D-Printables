"""Package and audit Gingerbread revision 05."""
from build_gingerbread_r03_orca import main
from build_gingerbread_r05 import OUT

if __name__ == "__main__":
    main(project=OUT/"gingerbread_45mm_r05_vyper.3mf")
