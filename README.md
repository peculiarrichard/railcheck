# RailCheck

A crowdsourced live status board for Nigerian bank and fintech transfer
rails.

## The problem

Nigerian transfer rails fail silently and often. Bank and fintech transfers
routinely fail or stall — sometimes for minutes, sometimes for days at
outage scale — with no reliable public signal indicating which rails are
currently affected. Downdetector-style tools don't cover this market
specifically, and general "is it down" pages don't capture the thing that
actually matters for this failure mode: was the money *debited without
being delivered*.

The people most exposed to this are POS agents and small merchants who
accept "transfer" as a payment method and have to decide, before releasing
goods or cash, whether a given bank's transfers are currently landing. A
single incident can leave an agent holding a debit alert with no funds to
show for it.

RailCheck exists to give that decision a real, current, crowdsourced signal:
anyone can report a failed, delayed, or successful transfer in under ten
seconds, and the board aggregates recent reports into a per-rail health
read over the last hour and the last 24 hours.

**Explicitly out of scope for v1:** accounts/login, push notifications,
SMS/USSD reporting, a native mobile app, historical analytics. The system
is scoped to the smallest version that's genuinely useful at the point of
decision — everything above is a v2 concern, justified by real usage.

## Architecture

```
Internet
   │  HTTP/HTTPS (80/443), SSH (22)
   ▼
┌───────────────────────────────────────────────────────────┐
│ EC2 (t3.micro, public subnet, Elastic IP)                  │
│                                                             │
│  ┌────────┐      ┌───────────────┐      ┌────────────────┐│
│  │ Caddy  │◄────►│ FastAPI (app) │◄────►│ Postgres (db)  ││
│  │ 80/443 │      │  Jinja2 board │      │ reports, rails ││
│  └────────┘      └───────────────┘      └────────────────┘│
│                 Docker Compose, single host                │
└───────────────────────────────────────────────────────────┘
```

One VPC, one public subnet, one instance. The whole app — a reverse proxy,
the FastAPI process, and Postgres — runs as three containers via Docker
Compose on a single `t3.micro`. There's no load balancer, no managed
database, no container orchestrator. That's a deliberate ceiling, not an
oversight: at this traffic profile, the operational cost of a distributed
setup outweighs its benefit, and a single boring host is easier to reason
about and cheaper to run.

### Application layer

- **FastAPI**, fully async, backed by **SQLAlchemy 2.0** (async engine) and
  **Alembic** migrations against Postgres.
- **Two tables**: `rails` (the ~25 tracked banks/fintechs, seeded via an
  Alembic data migration) and `reports` (one row per submission — rail,
  status, optional channel, reporting IP, timestamp). `status` and
  `channel` are enums stored by value with real Postgres `CHECK`
  constraints, not just application-level validation.
- **One aggregation query, not N.** The status board's 1h/24h health read
  per rail is computed in a single query using Postgres's
  `FILTER (WHERE ...)` clause on conditional aggregates, joined once against
  a 24h window, with the 1h counts as a subset of that same join. No
  per-rail, per-window round trips.
- **Rate limiting lives in Postgres**, not a separate in-memory limiter or
  Redis: a report is rejected if the same IP has a row in `reports` newer
  than the configured window. It reuses the same `(ip_address, created_at)`
  index the aggregation relies on, and it's correct by construction if this
  ever runs as more than one instance — an in-process limiter wouldn't be.
- **A thin service layer** (`app/services.py`) holds the one path a report
  can be created through — rate-limit check, rail validation, insert. Both
  the JSON API (`POST /api/reports`) and the plain HTML form (`POST
  /reports`) call into it, so the two entry points can't drift apart on
  validation or rate-limiting behavior. The HTML path exists because a
  `<form>` can't submit JSON without JavaScript, and this project has no
  SPA and no client-side framework — server-rendered Jinja2 templates only.

### Packaging

- Multi-stage-free single-stage **Dockerfile**, dependency-managed with
  **uv**, `uv sync --frozen` against a committed lockfile.
- The container's entrypoint runs `alembic upgrade head` before `exec`-ing
  uvicorn. Migrations are part of what the image *does on boot*, not a
  manual step a human runs separately — the same image behaves identically
  whether it's started with `docker run`, `docker compose up`, or by EC2's
  `user_data` on first boot.
- **Docker Compose** wires `caddy`, `app`, and `db` together for both local
  development and the deployed instance. `db` has a `pg_isready`
  healthcheck; `app` waits on it via `depends_on: condition:
  service_healthy`, so migrations never race against a Postgres that
  hasn't finished initializing. `app` doesn't publish its port to the host
  at all (`expose`, not `ports`) — only `caddy` is reachable from outside
  the Docker network, and it reverse-proxies to `app` internally.
- **Caddy** terminates the connection on 80/443. Without a domain, it
  serves plain HTTP — Let's Encrypt (which Caddy uses automatically) can't
  issue a certificate for a bare IP address. Pointing a real domain at the
  Elastic IP and swapping one line in the `Caddyfile` is all automatic
  HTTPS needs; no other config changes.

### Infrastructure (Terraform, AWS)

- **VPC** with a single public subnet, an internet gateway, and a route
  table sending `0.0.0.0/0` out through it.
- **Security group** with one resource per rule
  (`aws_vpc_security_group_ingress_rule` / `..._egress_rule`, not inline
  blocks on the security group itself), open on 80/443/22.
- **IAM**: the EC2 instance assumes a role via an instance profile. That
  role currently has *zero* attached policies beyond the trust policy —
  the app makes no AWS API calls, so there is nothing to grant yet. The
  role and profile exist so a real permission (log shipping, a secret read)
  has a single clean place to attach to later, without restructuring
  anything.
- **EC2**: one `t3.micro`, AMI resolved dynamically to the latest Ubuntu
  24.04 (never pinned to a stale ID), with a **user_data** script that
  installs Docker, clones this repo, and runs `docker compose up -d
  --build`. Because `user_data` only executes on first boot, the instance
  is configured to be replaced (`user_data_replace_on_change = true`)
  whenever that script changes — there's no other way to apply a
  boot-script change to a running box.
- **Elastic IP**, held as its own resource rather than relying on the
  subnet's auto-assigned public IP, so the address survives an instance
  replacement.
- **Remote state**: an S3 backend using Terraform's native `use_lockfile`
  locking (Terraform 1.10+) — no DynamoDB lock table, which is the now-
  deprecated pattern older guides still show.
- **Monitoring**: a CloudWatch alarm on the instance's `StatusCheckFailed`
  metric (AWS's built-in system+instance health check, no agent required),
  firing after two consecutive failed checks. Alarm notifications go
  through an SNS topic with an email subscription — CloudWatch alarms can
  only target an SNS ARN, not a raw email address directly. The email
  subscription requires a one-time manual confirmation click; Terraform
  can create it but can't confirm it for you.
- The S3 state bucket and a billing budget are created by a small,
  separate one-time bootstrap step, intentionally **not** part of this
  repo (it's tied to one specific AWS account and has no bearing on how
  the app runs). See **Deploying to AWS** below for what that step needs
  to do.

## Running locally

Fastest path — the full stack, exactly as it runs in production:

```
docker compose up --build
```

Visit `http://localhost`. `docker compose down -v` tears it down
completely, including the database volume.

Faster inner loop for active development (auto-reload, no image rebuild):

```
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

This needs its own Postgres instance — see `.env.example` for the expected
`DATABASE_URL` shape.

## Deploying to AWS

**Prerequisites:**

- An AWS account and a configured identity (`aws configure` or equivalent)
  with permission to create VPCs, EC2 instances, IAM roles, and S3 buckets.
- Terraform >= 1.12.
- An EC2 key pair created in your target region (for SSH access).
- This repo pushed to a **public** GitHub URL the instance can `git clone`
  at boot — either this repo directly or your own fork, passed via the
  `repo_url` variable.

**One-time account bootstrap** (not included in this repo — it's tied to a
specific AWS account and independent of the app's own lifecycle):

1. Create an S3 bucket for Terraform remote state: versioned, encrypted,
   public access blocked.
2. Paste that bucket's name into the `backend "s3"` block in
   `terraform/railcheck/versions.tf` (backend configuration can't reference
   variables, so this is a literal edit, not a `tfvars` entry).
3. Optionally, create an AWS Budget so unexpected spend gets flagged.

**Deploy:**

```
cd terraform/railcheck
terraform init
terraform plan
terraform apply
```

`terraform apply` outputs `public_ip` and `app_url` — the board is reachable
there once `user_data` finishes (a couple of minutes after the instance
launches; check `/var/log/cloud-init-output.log` on the instance if it
isn't up yet). Check `alert_email`'s inbox too — AWS sends an SNS
subscription confirmation that must be clicked before the health alarm
actually delivers anything.

```
terraform destroy
```

tears down the VPC, subnet, security group, IAM role, instance, and Elastic
IP completely. The state bucket and budget from the bootstrap step are
untouched — their lifecycle is intentionally independent of the app stack's.

**Variables** (`terraform/railcheck/variables.tf`), all overridable via
`terraform.tfvars` or `-var`:

| Variable | Default | Notes |
|---|---|---|
| `region` | `us-west-2` | |
| `project_name` | `railcheck` | prefix for resource names/tags |
| `instance_type` | `t3.micro` | |
| `key_pair_name` | `railcheck-key-pair` | must already exist in the target region |
| `ssh_allowed_cidr` | `0.0.0.0/0` | narrow to your own IP/32 to lock SSH down further |
| `repo_url` | this repo's URL | override if deploying from a fork |
| `alert_email` | *(required, no default)* | subscribed to the CloudWatch health alarm; set via `terraform.tfvars` (see `terraform.tfvars.example`) |

## API reference

- `POST /api/reports` — JSON body `{"rail_slug": "...", "status": "failed" \| "delayed" \| "worked", "channel": "app" \| "ussd" \| "pos" \| null}`. Returns `201` with the created report, `404` for an unknown rail, `429` if the reporting IP is rate-limited.
- `GET /api/status` — JSON array of `{slug, name, kind, status_1h, status_24h, reports_1h, reports_24h}` per rail. `status_*` is `healthy` / `degraded` / `down` / `unknown`.
- `GET /` — the server-rendered status board and report form.
- `POST /reports` — form-encoded submission from the HTML form; redirects back to `/` (Post/Redirect/Get) with a `?flash=` result indicator.

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | — | async SQLAlchemy connection string (`postgresql+asyncpg://...`) |
| `RATE_LIMIT_WINDOW_SECONDS` | `30` | minimum time between accepted reports from the same IP |

## Known limitations

- **No TLS yet, by necessity rather than choice.** Caddy is in place and
  terminates the connection, but automatic HTTPS needs a real domain name —
  Let's Encrypt won't issue a certificate for a bare IP. Until a domain is
  pointed at the Elastic IP, the site is plain HTTP.
- **Single instance, no failover.** Acceptable at current scale; a
  regional outage or instance failure takes the whole board down until
  it's manually recovered.
- **Postgres uses a default password.** Safe only because Postgres has no
  port published to the host — it's reachable exclusively from `app` over
  Docker's internal network, never from the internet. Worth replacing with
  a generated secret before hardening this further.
- **Rate limiting is per-IP globally, not per-rail.** A shared IP (e.g. an
  agent reporting on behalf of several transactions) is limited across all
  rails together, not per rail.
