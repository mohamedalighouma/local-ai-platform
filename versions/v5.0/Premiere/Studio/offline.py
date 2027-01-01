"""Use the project's local ISO BMFF reader in the lightweight Docker image."""
import edition,iso_probe,shutil,sys
from pathlib import Path
if not shutil.which("ffprobe"): edition.probe=iso_probe.probe
out=Path(sys.argv[1])
edition.test(out)
edition.render(out,Path(sys.argv[2]))
