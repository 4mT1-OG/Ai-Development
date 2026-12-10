<control>
{
  "schema": "stage-control-v1",
  "digest": "dedup: raw=0, unique=0, duplicates=0, partialFailures=2",
  "findings": [],
  "coverageIssues": [],
  "reviewerLedger": {
    "plannedLensIds": [],
    "materializedReviewerIds": [],
    "attestedLensIds": [],
    "materializedReviewerSourceIds": [],
    "validAttestationSourceIds": [],
    "ownerMap": [],
    "invalidAttestations": [],
    "missingPlannedLensIds": [],
    "missingAttestedLensIds": [],
    "unexpectedMaterializedReviewerIds": [],
    "unexpectedAttestedLensIds": [],
    "duplicateMaterializedReviewerIds": [],
    "setEquality": true,
    "sourceStatuses": [
      {
        "source": "triage",
        "displayName": "triage.main",
        "taskId": "task-1",
        "specId": "triage.main",
        "stageId": "triage",
        "status": "interrupted",
        "statusDetail": "interrupted",
        "errorType": "model_failure",
        "lastMessage": "pi-subagent run was cancelled"
      },
      {
        "source": "reviewers",
        "displayName": "reviewers.item",
        "taskId": "task-2",
        "specId": "reviewers.item",
        "stageId": "reviewers",
        "status": "skipped",
        "statusDetail": "skipped_after_dependency_failure",
        "errorType": "skipped",
        "lastMessage": "skipped because dependency triage.main did not complete"
      }
    ],
    "sourceCoverageFailures": [],
    "complete": true,
    "rawFindingIds": [],
    "dedupFindingIds": [],
    "validFindingIds": [],
    "invalidFindingIds": []
  },
  "rawFindingIds": [],
  "dedupFindingIds": [],
  "sourceStatusSummary": {
    "total": 2,
    "completed": 0,
    "nonCompleted": 2,
    "partialFailures": [
      {
        "source": "triage",
        "displayName": "triage.main",
        "taskId": "task-1",
        "specId": "triage.main",
        "stageId": "triage",
        "status": "interrupted",
        "statusDetail": "interrupted",
        "errorType": "model_failure",
        "lastMessage": "pi-subagent run was cancelled"
      },
      {
        "source": "reviewers",
        "displayName": "reviewers.item",
        "taskId": "task-2",
        "specId": "reviewers.item",
        "stageId": "reviewers",
        "status": "skipped",
        "statusDetail": "skipped_after_dependency_failure",
        "errorType": "skipped",
        "lastMessage": "skipped because dependency triage.main did not complete"
      }
    ]
  },
  "dedupSummary": {
    "complete": true,
    "rawCount": 0,
    "uniqueCount": 0,
    "duplicateCount": 0,
    "rawFindingIds": [],
    "dedupFindingIds": [],
    "dispositionFindingIds": [],
    "supportFindingIds": [],
    "lineageFindingIds": [],
    "duplicates": []
  }
}
</control>
<analysis>
Support helper completed deterministically.
</analysis>
<refs>
[]
</refs>