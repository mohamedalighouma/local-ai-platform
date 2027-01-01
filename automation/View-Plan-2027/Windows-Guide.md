# Windows quick start

**Mohamed Ali Ghouma | DevOps Engineer**

1. Open `%LOCALAPPDATA%\AI-Agents-365\View-Plan-2027` in Explorer. Read the plan via `View-Plan-2027.html`. Use `Open.cmd` to update only local campaign receipt information when Docker is available. The **Performance** tab accepts manual outcomes.
2. Run `Practice.cmd` for the five-minute exercise with case B. The dashboard and private production kit are on Windows. The downloadable ZIP also includes the media examples and separate audio.
3. For more cases open PowerShell in this directory. The supplied commands rely on the already installed local media image and do not install Python, contact a cloud service or start existing production workers. The image must already exist and include Python, FFmpeg and ffprobe. The studio launcher is limited to one CPU, one running instance, no network and the private projects folder for persistent output. Keep only trusted code and inputs here. The launcher checks an 11 GB floor on the host and refuses to run beside either production renderer. Verify actual free space against input size before a large job. Never count Docker's internal free space as extra storage.

```powershell
.\Studio.cmd lab/runbook.py all
.\Studio.cmd extended/clinic.py score
.\Studio.cmd extended/drills.py reference
```

4. For a workshop, prepare a project in `projects\pilot`. See the assembly guide for the exact media format. Keep each unique source recording. Supply your own review material. The following examples require real inputs. Map the Windows projects directory to `/projects` in each command. Use the same reviewed registry, keep the same language identity and stop on discrepancies.

```powershell
.\Studio.cmd assembly/assemble.py /projects/pilot/order.csv /projects/cut01
.\Studio.cmd intake/intake.py fingerprint class-2027-02-03 /projects/cut01
```

After preparing the review according to `intake/README.md`, the check command is `.\Studio.cmd intake/intake.py check class-2027-02-03 /projects/cut01 /projects/registry`. Only use record after genuine review and reconciliation. Use `.\Studio.cmd intake/tally.py mixed /projects/registry /projects/report-001.json` to export a local count to import on the 730 hours tab. Never publish from this report. Verify the original, any pending upload and any previous ID independently.

## Capacity after making the compact pilot

The 148-second English master uses 16,003,513 bytes, about 0.865 Mbps. At that rate the mixed plan would need about 282 GB for English masters alone. The older Byte measurement in the dashboard gives about 398 GB. With approximately 240 GB free and the 11 GB margin, those examples imply a shortfall of about 52–169 GB before recordings, dubs and backups. These are sample-based scenarios, not limits. Live screen recordings may require considerably more. Use the calculator with a measured full lesson. No campaign files should be removed to make room.
