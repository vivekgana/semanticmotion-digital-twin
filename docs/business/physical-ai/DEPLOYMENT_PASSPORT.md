# Physical AI Deployment Passport — proposed architecture
Versioned engineering evidence, not certification. Customer-controlled export; no confidential evidence in public repository.
```mermaid
flowchart TD
 A[Task requirements] --> B[Compatibility and BOM]
 B --> C[Device profile and digital twin]
 C --> D[SIL and HIL]
 D --> E[Guarded bench and local safety review]
 E --> F[Customer acceptance]
 F --> G[Versioned deployment passport]
 G --> H[Telemetry and regression review]
 H --> C
```
Required fields: schema_version, tenant_id, device_id, configuration_id, BOM revision and supplier evidence references, firmware/model/software versions and digests, twin profile digest, test suite version, test environment, timestamp, measured result and units, operating limits, unresolved faults, approval identity and scope, acceptance record, rollback artifact, evidence hashes and signature metadata. Store sensitive evidence separately with tenant-scoped access; hash canonical manifests, sign with managed keys, verify signature and revocation; do not publish customer hashes without permission. Evidence integrity is not evidence truth. Changes to hardware, firmware, model or limits invalidate affected tests and require reapproval.
Interfaces: existing intent -> bounded trajectory -> adapter; simulation default; local guarded hardware only. SemanticShield authorization before dispatch; independent local stop and manual reset; SLayer telemetry; SemanticPassport supplier evidence; Forge proposed workflows; Compute benchmark only. Merchant MCP quote/cart isolated from actuation, no live checkout/refund until verified.
MVP acceptance: synthetic manifest validates; altered artifact fails verification; missing test blocks readiness; changed firmware triggers revalidation; cross-tenant access denied; export reproducible; local safety evidence reviewed separately. No runtime changes in this PR.
