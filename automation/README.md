# Workflow and planning inventory

| Recovered source | Responsibility | Boundary |
|---|---|---|
| [View Plan](View-Plan-2027) and [preview](View-Plan-2027-Preview) | Intake, assembly, narration and local lab exercises | The 730-hour calendar was a plan |
| [Script Desk](Script-Desk-2027) and [five-minute variant](Script-Desk-2027-5min) | Programme JSON and executable lab rules | Original QA reported 365 synthetic rule sets with 27 cases each. FAIL and REVIEW are expected lesson outcomes |
| [Studio 011](011-lab) | Supporting experiment for Channel Programme | Planning and lab code only |
| [Detective](week1-detective-edit2), [French](week1-detective-fr), [Norman](week1-norman-am) | Earlier speech and speaker-check experiments | No release counts assigned |
| [Production workflows](linkedin/flows) | 12 campaign, six cross-platform, two growth, two insights and one smoke definition | 23 inactive n8n templates, no credentials |
| [Control](linkedin/control.py) | HTTP task dispatcher, PostgreSQL advisory lock, audit history and SQLite reconciliation | The original standalone writer was stopped at inspection |
| [Crosspost](linkedin/crosspost/service.py) and [insights](linkedin/insights) | Platform route checks and delivery adapters, Playwright and Buffer reporting | A configured route does not establish a successful post |

The production host runs separate n8n, PostgreSQL, audit, insights and crosspost containers. Flow 05 invokes the audit publish endpoint. The audit service serializes work through pg_advisory_xact_lock and calls the existing Buffer cycle. Keep the standalone loop stopped on that host.

The [Compose files](linkedin) preserve historical service topology. Preview and read-only state replace live overrides. Postgres 16 and 17 configurations are alternatives. Never attach an existing database volume to a different major version. The sibling campaign paths, private environment files, browser profile and local images are host dependencies. Use config validation only. An inactive workflow may still send requests if manually executed.
