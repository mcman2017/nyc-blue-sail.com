# -*- coding: utf-8 -*-
"""The Technologies page, as data.

One row per technology: its name, a short label, where Blue Sail ran it,
what it was used for, and the case study that describes it. A row belongs
here only if Blue Sail ran it or wrote with it, and a repository or the
founder's own record shows that. Tools Blue Sail only read about, and tools
the founder has used only for an employer, do not.

The "use" text may hold the same tokens as a page: {{f:name}}, {{fw:name}},
{{dm:2026-09}} and so on. It never holds a typed number.

WHERE
  onprem     the on-prem platform, 2024 to December 2026 (past tense)
  aws        in use on AWS now (present tense)
  dr         the pilot-light DR site on AWS, September 2026 (past tense)
  edge       Cloudflare, in front of both sides
  both       on-prem and on AWS
  ""         a language or a practice, not tied to one place

STUDY is (page, anchor) on the founder's portfolio. verify.py checks that
the page and the anchor exist in the portfolio's own build when that
repository is checked out beside this one.
"""

WHERE_LABEL = {
    "onprem": "On-prem",
    "aws": "AWS",
    "dr": "DR site on AWS",
    "edge": "Edge",
    "gcp": "Google Cloud",
    "both": "On-prem and AWS",
    "": "",
}

STUDY_LABEL = {
    "platform": "The platform",
    "hybrid-cloud": "Hybrid cloud",
    "ai-serving": "AI serving",
    "ai-engineering": "AI engineering",
    "operators": "Operators",
    "how-this-site-runs": "How it runs on AWS",
    "experience": "The founder\u2019s experience",
}

OWN = "Blue Sail\u2019s own"

GROUPS = [
    {
        "id": "on-prem",
        "fact": "tech_on_prem",
        "title": "On-prem platform",
        "teaser": "Kubernetes on bare metal, Rook-Ceph, MetalLB, kube-router, a GPU node.",
        "intro": "The on-prem side of Blue Sail\u2019s hybrid platform was a distributed Kubernetes cluster on bare metal, "
                 "from {{dy:2024}} through {{dm:2026-12}}. These rows are in the past tense for that reason.",
        "rows": [
            ("Kubernetes", "kubeadm", "onprem",
             "A distributed cluster on bare metal: a highly available control plane with stacked etcd, "
             "ARM64 workers and a GPU node. Secrets were encrypted at rest.",
             ("platform", "layer-kubernetes")),
            ("NVIDIA DGX Spark", "GPU node", "onprem",
             "{{f:gpu_memory_gb}} GB of unified memory, serving every local model Blue Sail ran.",
             ("platform", "layer-hardware")),
            ("kube-vip", "", "onprem",
             "Held the virtual address in front of the control plane.",
             ("platform", "layer-kubernetes")),
            ("containerd", "container runtime", "onprem",
             "Ran the containers on every node. After a power outage left it unable to restart them, "
             "a watchdog was added that clears the stuck state.",
             ("platform", "cold-start")),
            ("Flannel and kube-router", "", "onprem",
             "Flannel carried pod traffic. kube-router ran in firewall-only mode to enforce NetworkPolicy, "
             "which Flannel does not do.",
             ("platform", "layer-network")),
            ("MetalLB", "", "onprem",
             "Gave services load-balancer addresses on bare metal.",
             ("platform", "layer-network")),
            ("ingress-nginx", "", "onprem",
             "The ingress controller at the edge of the cluster.",
             ("platform", "layer-network")),
            ("pfSense", "firewall", "onprem",
             "The firewall at the edge of the on-prem network.",
             ("platform", "")),
            ("Rook-Ceph", "", "onprem",
             "Block and file storage, with pools kept at {{fw:ceph_replicas}} replicas on separate hosts.",
             ("platform", "layer-storage")),
            ("CNCF Distribution", "container registry", "onprem",
             "The private image registry in the cluster: {{f:registry_tags}} tags in {{f:registry_repos}} repositories.",
             ("platform", "layer-backup")),
            ("Kured", "", "onprem",
             "Rebooted nodes after automatic operating-system patches, one node at a time and only while "
             "storage was healthy.",
             ("platform", "layer-kubernetes")),
            ("Headlamp", "", "onprem",
             "The cluster\u2019s web UI, extended with Blue Sail\u2019s own security-dashboard plugin.",
             ("operators", "before")),
            ("Operator Lifecycle Manager", "", "onprem",
             "Ran in the cluster with a community catalog. quantum-ready ships a bundle for it, built and tested.",
             ("operators", "maturity")),
        ],
    },
    {
        "id": "cloud",
        "fact": "tech_cloud",
        "title": "Cloud",
        "teaser": "AWS for a DR site, compute, identity and delivery. Cloudflare at the edge. Google Cloud for recovery.",
        "intro": "Blue Sail was hybrid from the start: Cloudflare at the edge, Google Cloud for backups, and AWS, "
                 "first for a pilot-light disaster-recovery site in {{dm:2026-09}} and now for its public sites. "
                 "Rows from the DR site are in the past tense.",
        "rows": [
            ("Amazon EC2 and Auto Scaling", "", "aws",
             "One small ARM server in an Auto Scaling group of one. It holds no state, and the group replaces it "
             "every {{fw:host_max_days}} days.",
             ("how-this-site-runs", "rebuild")),
            ("Amazon Linux", "", "aws",
             "Each replacement server starts from the newest image, so patching is a new server and never "
             "an upgrade in place.",
             ("how-this-site-runs", "rebuild")),
            ("Amazon S3", "", "aws",
             "Each release of a site is one archive, written once and named for its commit. "
             "Terraform\u2019s state is kept there too.",
             ("how-this-site-runs", "change")),
            ("AWS IAM and OIDC", "", "aws",
             "GitHub Actions proves its identity with OIDC and receives credentials that expire within the hour. "
             "Each job has its own role, each site\u2019s deploy roles can publish that site and no other, "
             "and no access key is stored anywhere.",
             ("how-this-site-runs", "keys")),
            ("AWS Systems Manager", "", "aws",
             "Parameter Store holds each site\u2019s release pointers and its TLS key. "
             "Run Command and Session Manager take the place of SSH.",
             ("how-this-site-runs", "keys")),
            ("AWS CloudFormation", "", "aws",
             "Owns the long-lived foundations that should never drift: the trust with GitHub, the roles, "
             "the buckets and the budget.",
             ("hybrid-cloud", "split")),
            ("AWS Budgets", "", "aws",
             "A monthly budget on the account. The DR site had one of its own as a safety net.",
             ("hybrid-cloud", "cost")),
            ("AWS Lambda", "", "dr",
             "{{Fw:dr_lambdas}} handlers, with text-to-speech packaged as a container image.",
             ("hybrid-cloud", "moved")),
            ("AWS Step Functions", "", "dr",
             "{{Fw:dr_state_machines}} state machines ran content pipelines over those handlers, with each step, "
             "retry and failure visible in one place.",
             ("hybrid-cloud", "moved")),
            ("Amazon MQ", "", "dr",
             "A managed message broker, the most expensive piece of the DR site by the hour. The first design "
             "kept it inside a window budgeted at {{f:dr_mq_window_hours}} hours.",
             ("hybrid-cloud", "moved")),
            ("Amazon EFS", "", "dr",
             "A file system that the server and the Lambda functions both mounted.",
             ("hybrid-cloud", "moved")),
            ("Amazon VPC", "", "dr",
             "The network, its access rules and its private endpoints, owned by CloudFormation. "
             "The private tier had no route to the internet at all.",
             ("hybrid-cloud", "tradeoffs")),
            ("Cloudflare", "", "edge",
             "DNS and the proxy in front of every public site. On AWS the server accepts a connection only from "
             "Cloudflare\u2019s address ranges, and only with Cloudflare\u2019s client certificate.",
             ("how-this-site-runs", "request")),
            ("Cloudflare Tunnel", "", "dr",
             "One tunnel carried visitors into the DR site. A second let it reach the model on the on-prem GPU, "
             "and accepted a single machine identity and no person.",
             ("hybrid-cloud", "join")),
            ("Cloudflare Workers", "", "edge",
             "One Worker switched a live site between on-prem and AWS in about {{f:dr_worker_switch_s}} seconds. "
             "Another fetched outside web pages for an application in the cluster, so the cluster never "
             "connected to an address a user had typed.",
             ("hybrid-cloud", "switch")),
            ("Google Cloud Storage", "", "gcp",
             "Held the platform\u2019s off-site backups: encrypted snapshots of Vault and the identity database "
             "every {{fw:backup_hours}} hours, written by an identity that could add a backup and could neither "
             "read nor delete one.",
             ("platform", "layer-backup")),
            ("Workload Identity Federation", "Google Cloud", "gcp",
             "How the cluster\u2019s backup jobs signed in to Google Cloud: with their own Kubernetes identity, "
             "so no Google key was stored in the cluster.",
             ("platform", "layer-backup")),
            ("Secret Manager", "Google Cloud", "gcp",
             "Held the recovery identity that decrypts the backups, apart from its passphrase, with every read "
             "logged.",
             ("platform", "layer-backup")),
        ],
    },
    {
        "id": "ai",
        "fact": "tech_ai",
        "title": "AI",
        "teaser": "Local models behind Blue Sail\u2019s own gateway, guardrails, a model trained and steered "
                  "under measurement, and AI coding agents.",
        "intro": "Blue Sail served its own models to its own products from one GPU node, trained and steered "
                 "one of them there, and writes most of its software with AI coding agents.",
        "rows": [
            ("Ollama", "model runtime", "onprem",
             "Ran the models on the GPU node. From {{dm:2026-09}} it listened only on the node itself, "
             "behind the gateway.",
             ("ai-serving", "incident")),
            ("Gemma and Qwen", "open-weight models", "onprem",
             "The chat models served locally. Exactly one was allowed to be loaded at a time, and changing it "
             "was an operator\u2019s decision.",
             ("ai-serving", "design")),
            ("LLM gateway", OWN, "onprem",
             "A reverse proxy that became the only path to the GPU: {{fw:gateway_lanes}} lanes, "
             "{{f:gateway_tenants}} tenants, and a clean busy answer in place of an error. "
             "{{f:gateway_lines}} lines of TypeScript, with {{f:gateway_tests}} tests.",
             ("ai-serving", "design")),
            ("Llama Guard", "safety classifier", "onprem",
             "Judged each question put to the public assistant before the model saw it.",
             ("ai-serving", "guard")),
            ("Guard proxy", OWN, "onprem",
             "Authenticated the application, enforced a list of allowed models, clamped the length of an answer "
             "and wrapped the classifier. {{Fw:guard_policies}} written policies scanned questions on the way in "
             "and answers on the way out.",
             ("ai-serving", "guard")),
            ("Embedding models", "", "onprem",
             "{{Fw:gw_embedders}} embedding models were served through the gateway and kept loaded. One of them "
             "was closed to public callers.",
             ("ai-engineering", "retrieval")),
            ("Qdrant", "vector store", "onprem",
             "Held the public assistant\u2019s knowledge base of places and events in New York, with events that "
             "expired by date, and a second store of memories that could be rebuilt from its system of record.",
             ("ai-engineering", "retrieval")),
            ("Whisper", "speech to text", "onprem",
             "Transcribed spoken questions on the GPU node for an assistant offered in {{fw:sp_languages}} "
             "languages. The prompt sent with each clip was set by rule, after it was measured to change the "
             "transcript.",
             ("ai-engineering", "speech")),
            ("Ukrainian text to speech", "speech service", "both",
             "A service around an open Ukrainian voice model, on the GPU node and, for the DR site, packaged as "
             "a container image for AWS Lambda.",
             ("ai-engineering", "speech")),
            ("LoRA adapters", "fine-tuning", "onprem",
             "Trained overnight for an open-weight model by knowledge distillation, in a Kubernetes Job with no "
             "network on the GPU node. An adapter reached the served model only after a loss gate and an "
             "operator\u2019s switch.",
             ("ai-engineering", "training")),
            ("Weight ablation", "model editing", "onprem",
             "One behavior removed from an open-weight model\u2019s weights, checked on held-out prompts and "
             "control questions. The inverse of the edit was kept, so the original could still be served.",
             ("ai-engineering", "steering")),
            ("Activation steering", "run-time control", "onprem",
             "A vector added inside the model while it generated, through Blue Sail\u2019s patch to the "
             "llama.cpp server. Each request set its own strength, and none meant the stock model exactly.",
             ("ai-engineering", "steering")),
            ("SearXNG", "web search", "onprem",
             "Self-hosted search behind the assistant. Fetched pages were treated as hostile: a snippet that "
             "matched an injection pattern was discarded before the model saw it.",
             ("ai-serving", "guard")),
            ("Claude Code", "AI coding agent", "both",
             "Used across Blue Sail\u2019s repositories, working to a written plan and under a rules file in each "
             "one: read-only by default, every change to a live system approved first, and every merge the founder\u2019s.",
             ("operators", "rules")),
        ],
    },
    {
        "id": "security",
        "fact": "tech_security",
        "title": "Security and identity",
        "teaser": "Vault, Keycloak, cert-manager, network and admission policy, post-quantum tooling.",
        "intro": "Secrets, identity, certificates and policy on the on-prem platform, and the security tools "
                 "Blue Sail wrote for it.",
        "rows": [
            ("HashiCorp Vault", "", "onprem",
             "A {{fw:vault_nodes}}-node Raft cluster, unsealed with {{fw:vault_threshold}} of {{fw:vault_shares}} "
             "key shares. It was restored twice in a clean room, with two different keys, to prove that the backups "
             "worked without the cluster.",
             ("platform", "layer-secrets")),
            ("External Secrets Operator", "", "onprem",
             "Synced secrets from Vault into the namespaces that had been moved to it.",
             ("platform", "layer-secrets")),
            ("Sealed Secrets", "", "onprem",
             "The earlier way of keeping secrets in Git. The move from it to Vault was at its first stage.",
             ("platform", "layer-secrets")),
            ("Keycloak", "identity provider", "onprem",
             "Ran on PostgreSQL, with its credentials generated inside Vault. It was built, backed up and tested, "
             "and no application had yet been moved to sign in through it.",
             ("platform", "layer-secrets")),
            ("cert-manager", "", "onprem",
             "Issued and renewed every public certificate. Both of its failures are written up.",
             ("platform", "layer-certificates")),
            ("Kubernetes NetworkPolicy", "", "onprem",
             "{{f:netpols}} policies across {{f:netpol_namespaces}} namespaces, tested the way an attacker would: "
             "the last run made {{f:netpol_checks}} checks with none failing.",
             ("platform", "layer-network")),
            ("Admission policies and RBAC", "", "onprem",
             "Admission policies restrained the deployer itself and pinned the operator\u2019s scanner jobs to one "
             "image and fixed commands. RBAC kept the operator\u2019s controller from reading any Secret.",
             ("operators", "design")),
            ("NeuVector", "runtime security", "onprem",
             "Ran on every node of the cluster.",
             ("platform", "layer-observability")),
            ("Trivy", "image scanning", "onprem",
             "Scanned images in the cluster and produced their software bills of materials. Blue Sail\u2019s "
             "dashboard and its operator both read from it.",
             ("operators", "before")),
            ("age", "encryption", "onprem",
             "Encrypted every off-site backup inside the cluster, before it was written to cloud storage.",
             ("platform", "layer-backup")),
            ("quantum-ready", OWN, "onprem",
             "A Kubernetes operator that inventories and grades the cryptography in a cluster. It probes each "
             "endpoint for a hybrid post-quantum key exchange, applies {{f:qr_rules}} rules to what it finds, "
             "and exports in CycloneDX and SARIF.",
             ("operators", "what")),
            ("qt-vault", OWN, "onprem",
             "A secrets operator in the sealed-secret style, with hybrid post-quantum encryption.",
             ("operators", "before")),
            ("security-dashboard", OWN, "onprem",
             "A Headlamp plugin and a small service that ran Trivy scans as cluster jobs, kept their history "
             "and recorded which findings had been accepted as risks, and why.",
             ("operators", "before")),
        ],
    },
    {
        "id": "delivery",
        "fact": "tech_delivery",
        "title": "Automation and delivery",
        "teaser": "Flux, Helm, GitHub Actions, Terraform, Ansible, and the languages the code is in.",
        "intro": "How a change reaches a running system: by pull-request merge on-prem, and on AWS by a build "
                 "that has to prove its own commit.",
        "rows": [
            ("Flux", "GitOps", "onprem",
             "Reconciled the secrets platform, in {{f:flux_units}} units, and {{fw:flux_app_namespaces}} "
             "application namespaces from Git. It accepted only commits signed by GitHub\u2019s merge key, "
             "so a deploy was a pull-request merge and nothing else.",
             ("platform", "layer-delivery")),
            ("GitHub", "pull requests", "both",
             "Every change is a pull request: {{f:infra_prs_merged}} were merged in the platform\u2019s repository "
             "in {{fw:infra_months}} months.",
             ("platform", "how")),
            ("GitHub Actions", "", "both",
             "Runs the operator\u2019s tests against {{fw:qr_k8s_versions}} versions of Kubernetes, and builds, "
             "checks and deploys the sites on AWS.",
             ("how-this-site-runs", "change")),
            ("Helm", "", "onprem",
             "Installed the platform\u2019s components. Blue Sail\u2019s operators are packaged as charts.",
             ("operators", "what")),
            ("Terraform", "", "aws",
             "Owns what follows code on AWS: the server\u2019s launch template, its group, its parameters and its "
             "documents. The DR site used {{fw:dr_tf_stacks}} stacks and {{fw:dr_tf_modules}} modules.",
             ("hybrid-cloud", "split")),
            ("Ansible", "", "aws",
             "The server on AWS configures itself from Git when it starts, and checks again every "
             "{{f:converge_minutes}} minutes. Configuration is pulled and never pushed.",
             ("how-this-site-runs", "rebuild")),
            ("Caddy and Docker Compose", "", "aws",
             "Caddy serves the sites from a read-only container and checks Cloudflare\u2019s client certificate "
             "on every connection.",
             ("how-this-site-runs", "request")),
            ("Go", "", "",
             "quantum-ready: {{f:qr_go_lines}} lines, with as many lines of tests, {{f:qr_tests}} test functions "
             "and a reconciler for each of its {{fw:qr_kinds}} custom resource kinds.",
             ("operators", "tests")),
            ("TypeScript", "", "",
             "The LLM gateway, the public assistant\u2019s API with its {{f:api_tests}} tests, and the Headlamp plugin.",
             ("ai-serving", "how")),
            ("Python", "", "",
             "The builder and the checker behind this site, which use only the standard library; the security "
             "dashboard\u2019s backend; and the Lambda handlers and the failover console of the DR site.",
             ("how-this-site-runs", "numbers")),
            ("Bash", "", "",
             "The scripts that run on the hosts themselves: the cold-start watchdog on-prem, and release sync "
             "and self-checks on AWS.",
             ("platform", "cold-start")),
            ("envtest and kind", "", "",
             "A real API server and disposable clusters for the operator\u2019s tests and end-to-end runs.",
             ("operators", "tests")),
        ],
    },
    {
        "id": "observability",
        "fact": "tech_observability",
        "title": "Observability",
        "teaser": "Prometheus and Alertmanager, a dead-man\u2019s switch, and releases that report their own commit.",
        "intro": "What told Blue Sail that something was wrong. The case study is as plain about what did not.",
        "rows": [
            ("Prometheus and Alertmanager", "", "onprem",
             "{{f:alert_rules}} alert rules. Alert delivery was itself monitored, after it had failed silently.",
             ("platform", "layer-observability")),
            ("Dead-man\u2019s switch", "external check", "onprem",
             "Noticed from outside when the cluster stopped reporting.",
             ("platform", "layer-observability")),
            ("Slack", "", "onprem",
             "Where alerts were delivered, and where an operations agent on the GPU node took its instructions, "
             "so that the platform could be worked on while Kubernetes was down.",
             ("platform", "layer-observability")),
            ("Gateway metrics", OWN, "onprem",
             "The LLM gateway shipped {{f:gateway_alerts}} alerts of its own, and a counter of which caller still "
             "sent which model setting.",
             ("ai-serving", "rollout")),
            ("Release stamp", "", "aws",
             "Every release on AWS reports the commit it was built from. The deploy\u2019s smoke test reads it "
             "from the preview and fails unless it matches.",
             ("how-this-site-runs", "change")),
        ],
    },
    {
        "id": "proved",
        "fact": "tech_proved",
        "title": "Proved first, for the enterprise",
        "teaser": "OpenShift and Ansible Automation Platform, run here ahead of client work, with Splunk over the automation\u2019s logs.",
        "intro": "Blue Sail is where its founder proves a technology before deploying it in the enterprise. "
                 "The practice is older than the company. Each of these was stood up on the founder\u2019s own "
                 "platform ahead of enterprise work.",
        "rows": [
            ("Red Hat OpenShift", "", "",
             "A cluster stood up on the founder\u2019s own platform before OpenShift was deployed for clients "
             "at IBM and Kyndryl.",
             ("experience", "openshift")),
            ("Ansible Automation Platform", "", "",
             "Set up like an enterprise estate, to prove automation before it is deployed for a client.",
             ("experience", "proved")),
            ("Splunk", "", "",
             "{{Fw:splunk_dashboards}} dashboards over the automation platform\u2019s job logs.",
             ("experience", "proved")),
        ],
    },
]


def count(group_id=None):
    return sum(len(g["rows"]) for g in GROUPS if group_id in (None, g["id"]))


def check():
    """Stop on a malformed row. Called by facts.py, so every build runs it."""
    seen = set()
    for g in GROUPS:
        for row in g["rows"]:
            if len(row) != 5:
                raise SystemExit("technologies: a row in '{}' does not have five fields".format(g["id"]))
            name, label, where, use, study = row
            if name in seen:
                raise SystemExit("technologies: '{}' is listed twice".format(name))
            seen.add(name)
            if where not in WHERE_LABEL:
                raise SystemExit("technologies: '{}' has an unknown place '{}'".format(name, where))
            if study[0] not in STUDY_LABEL:
                raise SystemExit("technologies: '{}' links to an unknown case study '{}'".format(name, study[0]))
            if not use.strip().endswith("."):
                raise SystemExit("technologies: the text for '{}' should end with a period".format(name))
