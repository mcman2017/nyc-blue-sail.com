# -*- coding: utf-8 -*-
"""Every number the site shows, in one place.

Pages never type a figure. They write {{f:name}} and the build puts the
value here into the page inside a marked span. verify.py then fails the
build if a page shows anything else, or shows a number that is not listed
here.

Each entry: name -> (display text, where it comes from).

Two kinds of entry
  SHARED  figures that also appear on the founder's portfolio, theclamlife.com.
          They are copied from that site's facts.py, and verify.py compares
          the two files whenever that repository is checked out beside this
          one, so the two sites cannot disagree.
  LOCAL   figures about this site alone: how many technologies it lists.
          They are counted from data/technologies.py, and verify.py counts
          the rows on the built page a second time.

Repository names in the sources: "infra" is kubernetes-infrastructure,
"gateway" is llm-gateway. Most of these repositories are private; the
source says which file a figure was read from, so it can be shown on request.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))

import technologies as T  # noqa: E402

T.check()

SHARED = {
    # ---- the founder
    "years_total": ("20", "from the founder's first role in January 2007 to December 2026, to the nearest year"),
    "years_wall_street": ("12", "Fidessa January 2007 to March 2015, Tradeweb to April 2019"),
    "years_enterprise": ("7", "IBM from September 2019, then Kyndryl, to December 2026, to the nearest year"),

    # ---- the on-prem platform
    "gpu_memory_gb": ("128", "NVIDIA DGX Spark unified memory, as sold"),
    "ceph_replicas": ("3", "infra rook-ceph pools: size 3, failure domain host"),
    "infra_prs_merged": ("180", "merged pull requests in the infra repository, counted 21 December 2026"),
    "infra_months": ("6", "the infra repository's history: 14 June to 12 December 2026"),
    "netpols": ("143", "NetworkPolicies enforced on 4 December 2026; infra docs/quantum-ready-rollout.md"),
    "netpol_namespaces": ("31", "namespaces covered by the NetworkPolicies enforced on 4 December 2026; infra docs/quantum-ready-rollout.md"),
    "netpol_checks": ("171", "connection checks in the last policy test, none failing; gitops docs/GITOPS.md"),
    "alert_rules": ("260", "alert rules in the infra repository's monitoring tree"),
    "recovery_minutes": ("14.5", "minutes to healthy, unaided, after the 3 December 2026 power outage; infra scripts/cold-start/README.md"),
    "outage_hours": ("17", "hours the workers stayed NotReady after the 3 July 2026 power outage; infra scripts/cold-start/README.md"),
    "vault_nodes": ("3", "Vault Raft members; vault README"),
    "vault_shares": ("5", "Shamir unseal shares; vault README"),
    "vault_threshold": ("3", "shares needed to unseal; vault README"),
    "flux_units": ("23", "Flux units for the secrets platform; gitops CLAUDE.md"),
    "flux_app_namespaces": ("10", "application namespaces enrolled in Flux; infra scripts/flux-apps/enrolled.txt"),
    "backup_hours": ("6", "interval of Vault, Keycloak and etcd backups; vault and infra disaster-recovery docs"),
    "registry_tags": ("757", "image tags in the in-cluster registry; infra docs/container-registry.md"),
    "registry_repos": ("86", "image repositories in the in-cluster registry; infra docs/container-registry.md"),

    # ---- AI serving
    "gateway_tenants": ("19", "tenants in gateway policy/tenants.yaml"),
    "gateway_lanes": ("3", "lanes: private, internal, public; gateway policy"),
    "gateway_tests": ("122", "test cases in the gateway repository"),
    "gateway_lines": ("4,171", "lines of TypeScript under src, tests included; gateway repository"),
    "gateway_alerts": ("7", "alerts shipped with the gateway; gateway k8s/50-prometheusrule.yaml"),
    "guard_policies": ("5", "policy files enforced by the ask-amac API; ask-amac k8s/50-configmaps"),
    "api_tests": ("557", "test cases for the ask-amac API"),

    # ---- AI engineering
    "gw_embedders": ("3", "embedding models the gateway allows; gateway policy/models.yaml"),
    "sp_languages": ("7", "languages ask-amac.com was offered in; ask-amac README"),

    # ---- operators
    "qr_days": ("9", "days from the first commit to the last, 4 to 12 December 2026; quantum-ready history"),
    "qr_tests": ("534", "Go test functions in quantum-ready"),
    "qr_go_lines": ("38,550", "lines of non-test Go in quantum-ready"),
    "qr_kinds": ("6", "custom resource kinds; quantum-ready config/crd/bases"),
    "qr_rules": ("31", "grading rules; quantum-ready"),
    "qr_k8s_versions": ("3", "Kubernetes versions the envtest suite runs against in CI"),

    # ---- the pilot-light DR site on AWS, September 2026 (a private repository; figures from its README and history)
    "dr_tf_stacks": ("3", "Terraform stacks in the DR site's repository"),
    "dr_tf_modules": ("7", "Terraform modules in the DR site's repository"),
    "dr_lambdas": ("12", "Lambda handlers in the DR site's repository"),
    "dr_state_machines": ("3", "Step Functions state machines in the DR site's repository"),
    "dr_mq_window_hours": ("48", "hours the Amazon MQ broker was budgeted to exist; the DR site's README"),
    "dr_failover_window_s": ("35", "seconds visitors saw the maintenance page during the failover to AWS, measured live on 6 September 2026; the DR site's commit history"),
    "dr_failback_window_s": ("38", "seconds visitors saw the maintenance page during the failback, measured live on 6 September 2026; the DR site's commit history"),
    "dr_worker_switch_s": ("3", "seconds for a re-uploaded Worker to take effect at the edge, approximately; the DR site's README"),

    # ---- proved first, for the enterprise
    "splunk_dashboards": ("11", "Splunk dashboards over the Ansible Automation Platform's job logs; the founder's statement of 22 December 2026"),

    # ---- on AWS now
    "site_month": ("$4.45", "one public address and 10 GB of disk for a month of 730 hours, with the server inside its free hours; worked out in the portfolio's facts.py from AWS prices"),
    "host_max_days": ("7", "age in days at which the group replaces a server; aws-infra terraform/compute.tf"),
    "converge_minutes": ("30", "how often the server checks the infrastructure repository for changes; aws-infra ansible/roles/converge"),
    "page_budget_kb": ("100", "page weight budget enforced by verify.py"),
}

LOCAL = {
    "tech_total": (str(T.count()), "rows in data/technologies.py"),
    "tech_groups": (str(len(T.GROUPS)), "groups in data/technologies.py"),
}
for _g in T.GROUPS:
    LOCAL[_g["fact"]] = (str(T.count(_g["id"])), "rows in the group \u201c{}\u201d in data/technologies.py".format(_g["title"]))

FACTS = dict(SHARED)
FACTS.update(LOCAL)

# Switches for things that are not true yet. None is needed today.
FLAGS = {}

# Plain strings used in templates (not numbers). The ones in SHARED_TEXT are
# compared with the portfolio's facts.py, like the shared figures.
TEXT = {
    "company": "Blue Sail Technologies",
    "founder": "Anthony McAniff",
    "tagline": "AI-native engineering for hybrid cloud.",
    "founded": "January 2025",
    "origin": "https://bluesailnyc.com",
    "portfolio": "https://theclamlife.com",
    "linkedin": "https://www.linkedin.com/in/anthony-mcaniff/",
    "github": "https://github.com/mcman2017",
}
SHARED_TEXT = {"company": "company", "founder": "name", "portfolio": "origin",
               "linkedin": "linkedin", "github": "github"}
