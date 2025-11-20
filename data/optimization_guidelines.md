
# Cloud Cost Optimization Knowledge Base

This document provides best practices and actionable rules for minimizing cloud costs across AWS and Azure environments.

---

## AWS EC2 Optimization
- **Right-Sizing:** If average CPU utilization < 20% for more than 50% of active hours, downgrade instance type (e.g., from t3.medium → t3.micro) to save ~30%.
- **Reserved Instances:** Use Reserved or Savings Plans for workloads with predictable usage (>70% uptime for >1 year) — potential savings up to 45%.
- **Spot Instances:** Use Spot for batch or fault-tolerant jobs. Savings: 50–70%.
- **Idle Detection:** Stop EC2 instances idle >24 hours. Idle instance = 100% cost waste.
- **Region Optimization:** Choose cheaper regions (e.g., us-east-1 vs ap-south-1) where latency allows.

---

## Azure Virtual Machines
- **Auto-Shutdown:** Shut down idle VMs; Azure charges $0 when VM is deallocated.
- **Right-Sizing Rule:** If average CPU utilization < 10% for 7 consecutive days, downsize VM tier (e.g., D2s_v3 → B2s).
- **Reserved VM Instances:** Commit to 1-year or 3-year reserved instances for steady workloads (25–40% savings).
- **Schedule Non-Production VMs:** Auto-stop during off-hours (e.g., 8PM–8AM, weekends).
- **Monitor Disks:** Remove unattached managed disks.

---

## Storage Optimization (AWS S3 / Azure Blob)
- **Lifecycle Policy:** Move data to lower-cost tiers after 30 days of infrequent access (e.g., S3 Glacier, Azure Cool).
- **Delete Orphan Data:** Identify and remove objects or blobs unused for >90 days.
- **Compression:** Use gzip or zstd for text/csv/json data before storage.
- **Version Control:** Limit versions to reduce duplicate storage costs.
- **Cross-Region Transfers:** Avoid unnecessary inter-region data movement.

---

## Database Optimization (RDS / SQL / CosmosDB)
- **Instance Rightsizing:** Monitor CPU and connections; downgrade if average CPU < 15%.
- **Auto-Suspend:** Use auto-pause for dev/test databases.
- **Reserved Capacity:** Enable reserved pricing for predictable usage.
- **Storage Cleanup:** Remove old backups older than 30 days.

---

## General Cost Governance
- **Tagging:** Tag all resources with `Environment`, `Owner`, and `CostCenter` for tracking.
- **Alerts:** Create cost anomaly alerts (>20% month-over-month increase).
- **Budgets:** Define budgets per team/project and auto-notify on 80% utilization.
- **Reports:** Generate weekly cost optimization summaries.
- **Automation:** Integrate cleanup policies using serverless (AWS Lambda / Azure Function).

---

## Summary Table of Typical Savings

| Category | Optimization | Est. Savings (%) | Frequency |
|-----------|---------------|-----------------|------------|
| EC2 / VM | Right-sizing | 20–40 | Monthly |
| EC2 / VM | Spot / Reserved usage | 45–70 | Quarterly |
| S3 / Blob | Lifecycle to cold tiers | 40–80 | Monthly |
| Databases | Auto-suspend unused | 25–60 | Weekly |
| Governance | Tagging & alerts | Indirect | Continuous |

---

_Last Updated: 2025-11-11_
