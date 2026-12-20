"""Package and audit the Gingerbread V05 revision 03 Vyper project."""
import json
from pathlib import Path
import sys

from build_gingerbread_r03 import EMBOSSER, OUT, PREVIOUS, ROOT

sys.path.insert(0, str(ROOT.parent/"snowman_v02"))
from audit_snowman_r03_orca import verify
from build_snowman_r03_orca import generate

PROJECT = OUT/"gingerbread_45mm_r03_vyper.3mf"
TEMPLATE = PREVIOUS/"gingerbread_v05_v2_toolset.3mf"
PROFILE_TEMPLATE = (ROOT.parent/"snowman_v02/releases/03-chamfered-embossers"
                    /"snowman_45mm_r03_vyper.3mf")
LAYOUT = (
    ("Main cutter, embosser and handle", (0, 0),
     (EMBOSSER, "01_main_cutter", "04_embosser_handle")),
    ("Bow cutter and pusher", (1, 0), ("03_bow_cutter", "05_bow_pusher")),
)


def main(project=PROJECT, template=TEMPLATE):
    if len(sys.argv) == 2:
        sliced = Path(sys.argv[1])
        audit = verify(sliced, project=project, layout=LAYOUT, stamp_features={EMBOSSER: 4},
                       detail_sections={EMBOSSER: {6.0: 11, 6.6: 1}})
        project.write_bytes(sliced.read_bytes())
        (project.parent/"orca-slice-audit.json").write_text(json.dumps(audit, indent=2)+"\n")
        print("Gingerbread Orca project verified with two raft layers and all body and bow features.", flush=True)
    else:
        generate(template_path=template, project=project, layout=LAYOUT, profile_template=PROFILE_TEMPLATE)


if __name__ == "__main__":
    main()
