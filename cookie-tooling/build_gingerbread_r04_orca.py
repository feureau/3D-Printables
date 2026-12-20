"""Package and audit Gingerbread revision 04."""
from build_gingerbread_r03_orca import main
from build_gingerbread_r04 import OUT

if __name__ == "__main__":
    main(project=OUT/"gingerbread_45mm_r04_vyper.3mf")
