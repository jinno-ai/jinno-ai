# Active AUTO Decisions (cache) — safe to delete

## AUTO:GitClone.depth:shallow
- Status: ACTIVE
- Chosen: git clone --depth=1（シャロークローン）
- Policy: industry_convention + storage_efficiency
- Expires After Runs: 20
- Linked: ASM-GIT-CLONE-001
- Revert Triggers: primary_evidence_contradiction, disk_space_not_concern