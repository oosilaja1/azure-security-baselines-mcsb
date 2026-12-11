# Azure Security Baselines: Consolidated and Updated (December 2026)

This repository holds a single Excel workbook that replaces 107 legacy Azure service security baseline spreadsheets (Azure Security Benchmark v1.0, v1.1 and v2.0, published by Microsoft in May 2022). It updates them to what Microsoft publishes today:

- **Microsoft cloud security benchmark (MCSB) v2 (preview)**: the current control catalog (81 controls in 12 domains, including the new Artificial Intelligence Security domain).
- **MCSB v1 service baselines**: the current per-service security baselines on Microsoft Learn (Microsoft has not yet published v2 service baselines).

## Download

- **[Download the workbook (.xlsx)](https://github.com/oosilaja1/azure-security-baselines-mcsb/raw/main/Azure%20Security%20Baselines%20-%20Consolidated%20MCSB%20Dec%202026.xlsx)** (direct download)
- **[Interactive explorer](https://oosilaja1.github.io/azure-baselines-explorer/)**: search controls, look up framework requirements, filter service baselines and copy an audit checklist in the browser
- Also available on the portfolio site: [oosilaja1.github.io, Program 09](https://oosilaja1.github.io/#azure-security-baselines)

## Benchmark lineage

| Version | Status | Framework mappings |
|---|---|---|
| Azure Security Benchmark (ASB) v1 | Superseded | CIS Controls v7.1 |
| ASB v2 | Superseded | CIS Controls v7.1, NIST SP 800-53 Rev. 4 |
| ASB v3 | Superseded | CIS v7.1 / v8, NIST SP 800-53 Rev. 4, PCI-DSS v3.2.1 |
| MCSB v1 (October 2022 rebrand of ASB) | Current basis of all service baselines | CIS v8, NIST SP 800-53 Rev. 4, PCI-DSS v3.2.1 |
| MCSB v2 (public preview, announced November 2025) | Current control catalog; Microsoft states it supersedes v1 | NIST SP 800-53 Rev. 5, PCI-DSS v4, CIS v8.1, NIST CSF 2.0, ISO 27001:2022, SOC 2 |

## Workbook contents

| Tab | What it contains |
|---|---|
| Read Me | Verification findings, version lineage, how to use the workbook, and sources |
| Service Crosswalk | 69 legacy services mapped to current name, status (current, renamed, replaced, retired, no baseline), Learn update date, and link |
| MCSB v2 Controls (Preview) | 81 controls with security principle, risk, MITRE ATT&CK, implementation guidance, criticality, and six framework mappings |
| MCSB v1 Controls | MCSB v1 controls with CIS v8, NIST 800-53 r4 and PCI-DSS 3.2.1 mappings, plus a lookup showing whether each control remains in v2 |
| Service Baselines (MCSB v1) | 1,147 feature-level rows across 64 services: support, default state, responsibility, guidance, Azure Policy definitions, references, and the NIST SP 800-53 Rev. 5, ISO 27001:2022, PCI-DSS v4, CIS v8.1, NIST CSF 2.0 and SOC 2 requirements for each row |
| Security Profiles | High-impact service behaviors for each service |

## Key changes since the legacy files

- **Retired services:** Cloud Services (classic) (31 August 2024), Azure Database for MySQL Single Server (16 September 2024), Azure Database for PostgreSQL Single Server (28 March 2025), Azure Database for MariaDB (19 September 2025), Azure Data Lake Analytics (29 February 2024).
- **No current Azure service baseline:** Microsoft Entra ID (formerly Azure Active Directory), Microsoft Defender for Identity, Service Fabric.
- **Renamed:** Azure Security Center to Microsoft Defender for Cloud; Azure Sentinel to Microsoft Sentinel; Hyperscale (Citus) to Azure Cosmos DB for PostgreSQL; Azure AD Domain Services to Microsoft Entra Domain Services; Virtual Network NAT to Azure NAT Gateway.
- **MCSB v2 removes** the Governance and Strategy domain (GS-1 to GS-11) and IM-9, and **adds** AI-1 to AI-7.

## How it was built

The `scripts/` folder contains the Python used to build the workbook:

1. `mapping.py` maps each legacy service to its current Microsoft Learn baseline and status.
2. `scrape.py` pulls each current baseline from Microsoft Learn.
3. `parse_v2.py` extracts the MCSB v2 (preview) controls and mappings.
4. `build.py` assembles the workbook.

## Sources and attribution

All benchmark and baseline content is published by Microsoft and remains Microsoft's content. This repository consolidates and reorganizes it for reference; it is not an official Microsoft publication.

- [Microsoft cloud security benchmark v2 (preview) overview](https://learn.microsoft.com/en-us/security/benchmark/azure/overview)
- [Security baselines for Azure overview](https://learn.microsoft.com/en-us/security/benchmark/azure/security-baselines-overview)
- [MCSB v2 to CIS Controls v8.1 mapping](https://learn.microsoft.com/en-us/security/benchmark/azure/mcsb-v2-cis-controls-mapping)
- [Microsoft SecurityBenchmarks repository](https://github.com/MicrosoftDocs/SecurityBenchmarks)

Content retrieved 11 December 2026. Re-check Microsoft Learn when MCSB v2 leaves preview or when MCSB v2 service baselines are published.

## Maintainer

Olukayode Osilaja
