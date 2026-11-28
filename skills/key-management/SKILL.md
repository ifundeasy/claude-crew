---
name: key-management
description: Design or review cloud encryption keys in KMS or Key Vault read-only — key hierarchy, envelope encryption, key policies separating admins from users, rotation, and deletion protection. Use when keys are created, changed, audited, or deleted.
---

# Key management

## Rules
- Never handle key material or secrets. Read metadata and policies only; never export or import key material, and never call a cryptographic operation (encrypt, decrypt, generate data key, sign, wrap, unwrap) to test access.
- Deleting a key destroys every ciphertext under it; disabling one stops every service that uses it. Never propose deletion without usage evidence over the full retention of the data the key protects, a disable-first period, and the data owner's decision through the orchestrator.
- Separation of duties: key administrators manage, key users use, and no principal holds both on one key. Count everything that grants access: key policy, IAM or role bindings, grants, tags and aliases used for access, and vault access policies.
- Rotation periods come from the organisation's standard or a stated requirement; NIST SP 800-57 Part 1 Rev. 5 (May 2020) gives cryptoperiod guidance. Platform defaults are facts, not requirements.
- Choices between customer-managed and provider-managed keys, and key layouts, go to `decision-record` with options and one Recommendation.
- IAM in key policies and bindings: `iam-policy-review`. Severity: [severity-scale.md](../security-architecture-review/severity-scale.md).

## Platform facts
| Topic | AWS KMS | Google Cloud KMS | Azure Key Vault |
|---|---|---|---|
| Rotation | Automatic for symmetric keys with KMS-generated material; default 365 days, range 90 to 2,560 days; on-demand rotation also for imported material; asymmetric, HMAC, and custom key store keys rotate manually; AWS managed keys rotate yearly | Automatic for symmetric keys only; Google names 90 days as an example, not a requirement | Rotation policy per key; minimum 7 days after creation and before expiry; Microsoft advises rotating at least every two years |
| Rotation effect | Does not re-encrypt data or rotate data keys already issued | Does not re-encrypt data; old versions stay enabled and billed until destroyed | Re-wraps data encryption keys, does not re-encrypt data; keep old versions enabled until re-wrapping completes |
| Deletion protection | Scheduled deletion waits 7 to 30 days (default 30), then is irreversible; disable instead when unsure | Key version destruction waits 24 hours to 120 days (default 30), set only at key creation; organisation policy "Minimum destroy scheduled duration per key" | Soft delete 7 to 90 days (default 90), set at vault creation, cannot be turned off; purge protection off by default, required by most integrated services |
| Administrator role | Key administrators statement (`kms:Put*`, `kms:Create*` incl. grants, `kms:ScheduleKeyDeletion`); no cryptographic use, but can grant itself use | Cloud KMS Admin | Key Vault Crypto Officer; `Contributor` on a vault using access policies can grant itself data access |
| User role | `kms:Encrypt`, `kms:Decrypt`, `kms:ReEncrypt*`, `kms:GenerateDataKey*`; grants only with `kms:GrantIsForAWSResource` | Cloud KMS CryptoKey Encrypter/Decrypter | Key Vault Crypto User; Key Vault Crypto Service Encryption User (wrap and unwrap only) for service identities |
| Scope conditions | `kms:ViaService`, `kms:CallerAccount`, `kms:EncryptionContext:` keys, `aws:PrincipalOrgID` | Key project separation; `gcp.restrictCmekCryptoKeyProjects`; IAM deny policies | Role assignment at key or vault scope; one vault per application and environment |
| Key-use audit | KMS calls are management events; cryptographic calls are Read events; a trail can exclude KMS events | Cryptographic calls are Data Access (`DATA_READ`) logs, which need enabling; key changes are Admin Activity | Diagnostic setting category `AuditEvent` (operations such as `KeyDecrypt`, `KeyRotate`, `KeyPurge`) |
| External access check | IAM Access Analyzer external access findings read key policies and grants | Security Command Center finding "KMS Role Separation" | Defender for Cloud and Azure Policy (for example rotation policy within a set number of days) |

Sources, accessed 2026-11-28: docs.aws.amazon.com (KMS "Rotate AWS KMS keys", `EnableKeyRotation`, "Delete an AWS KMS key", "Default key policy"; CloudTrail "Logging management events"; IAM Access Analyzer supported resource types), docs.cloud.google.com (KMS key rotation, destroy and restore, create key, separation of duties, audit logging), learn.microsoft.com (Key Vault soft delete, key rotation, RBAC guide, logging), csrc.nist.gov (SP 800-57 Part 1 Rev. 5).

## Customer-managed or provider-managed
| Factor | Provider-managed key | Customer-managed key | External or dedicated HSM key |
|---|---|---|---|
| Who controls the policy | Provider | Organisation | Organisation, plus the key store operator |
| Second access-control layer on data | No | Yes: reading needs data and key permission | Yes |
| Crypto-shredding by disabling or deleting the key | No | Yes | Yes |
| Key-use audit per call | Limited | Yes, when logged | Yes, plus the store's own logs |
| Rotation | Provider schedule | Configurable | Manual or store-specific |
| Cost and operational risk | Lowest | Per-key and per-request charges (verify live); deletion is data loss | Highest; availability depends on the external store |

Use a customer-managed key where a requirement or data classification demands it, where a separate access layer or cross-account sharing control is needed, or where crypto-shredding is the deletion method (`data-retention`); otherwise prefer provider-managed keys.

## Checks
| Check | Finding when | Fix |
|---|---|---|
| Ownership | A key without owner team, purpose, data class, or known consumers | Record them; unknown keys are open items, never deletion candidates |
| Administrator and user separation | One principal can both change the policy or schedule deletion and use the key; a Project Owner on the key project | Split identities; dedicated key project or account; deny policies |
| Broad principals | `Principal: "*"`, `allUsers`, `allAuthenticatedUsers`, or another account's root without conditions | Named principals with organisation, account, or service conditions |
| Root delegation | The default "Enable IAM User Permissions" statement present while IAM policies grant `kms:*` widely | Review the IAM side with `iam-policy-review`; keep the statement to avoid an unmanageable key |
| Grants and lockout | Grants to external or broad principals; `BypassPolicyLockoutSafetyCheck` used | Retire unneeded grants; remove the bypass from code |
| Tags and aliases | Principals that can tag or alias keys used in access conditions | Restrict tag and alias changes to key administrators |
| Deletion protection | Waiting period below the organisation's standard; purge protection off on a vault holding customer-managed keys; deletion rights outside administrators | Maximum practical waiting period; purge protection on; restrict deletion rights |
| Rotation | Automatic rotation off where supported and required; manual-rotation keys with no rotation record | Enable with the required period; schedule manual rotation with an owner |
| Cross-account and cross-region | External use not pinned by account and conditions; multi-Region replicas nobody owns | Pin principals and conditions; assign replica owners |
| Audit | Key-use events excluded or not enabled; no alert on disable, deletion scheduling, destroy, purge, or policy change | Log key use for keys protecting critical data (`logging-architecture`); tamper alerts |

## Procedure
1. **Inventory** keys per account, project, region, and vault: type, origin, manager, state, rotation, policy, grants, tags, aliases, creation date (read-only describe, get-policy, list-grants, rotation-status calls).
2. **Map** each key to the data stores, backups, and logs it protects, with data class and owner (`resource-dependency-mapping`).
3. **Check** every row of the checks table; review the effective policy with `iam-policy-review`.
4. **Usage.** Last use per key from audit logs over a window covering the protected data's retention; state where key-use logging is missing.
5. **Score** findings; propose fixes as code diffs (policy, rotation, protection) with `infrastructure-as-code`.
6. **Hand over** each key change for an independent `change-security-review`; any disable or delete is a separate decision with its irreversible part named.

## Output
| Key (ID or alias) | Container, region | Type and origin | Manager | Owner | Protects (stores, data class) | Administrators | Users | Rotation | Deletion protection | Cross-account | Last use (window) | Findings |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Then: findings (severity, R and I, evidence, fix); key hierarchy diagram for the scope; decisions with options and one Recommendation.

## Quality checklist
- [ ] No cryptographic call was made and no key material or secret appears anywhere.
- [ ] Every key has an owner, purpose, and consumers, or is an open item.
- [ ] Administrators and users are listed per key from the effective policy, grants, and IAM together.
- [ ] Rotation and deletion protection are checked against the stated standard with platform limits cited.
- [ ] Every disable or delete proposal has usage evidence over the full data retention and a disable-first step.

## Pitfalls
- Reading only the key policy and missing the grants or IAM policies that the account-root statement enables.
- Deleting a key "unused for 90 days" that protects backups or archived logs read once a year.
- Excluding KMS or Data Access events to save cost, then having no record of who decrypted what.
