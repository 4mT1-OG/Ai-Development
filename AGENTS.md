# Repository Guidelines

The base guide for this repository is [`agent-memory/Operation-Guide.md`](agent-memory/Operation-Guide.md).

Process definitions are canonical in [`agent-memory/References/processes/`](agent-memory/References/processes/) and are never copied or duplicated (see the Process Referencing Rule in the Operation Guide).
```mermaid
flowchart TD
  Start([Proposal or requested work]) --> Intake["Pi-Bolt: deduplicate, associate project,<br/>check authoritative project note"]
  Intake --> Planning["Parent: proposition → planning<br/>Pi: clarify goal and draft plan"]
  Planning --> PlanGate{"OMP: plan and criteria approved?"}

  PlanGate -->|No: revise| Planning
  PlanGate -->|Yes| Dispatch["OMP: create atomic subtask cards,<br/>assign owners and next agents"]
  Dispatch --> InProgress["Parent: planning → in-progress"]
  InProgress --> Select{"Select workflow recipe"}

  Select --> R1
  Select --> C1
  Select --> S1
  Select --> I1
  Select --> P1

  subgraph Research["Research recipe"]
    R1["Frame questions"] --> R2["Gather sources"]
    R2 --> R3["Normalize claims"]
    R3 --> R4["Verify claims"]
    R4 --> R5["Synthesize findings"]
  end

  subgraph CodeReview["Code review recipe"]
    C1["Set review scope and baseline"] --> C2["Inspect changes"]
    C2 --> C3["Check correctness, tests, and risks"]
    C3 --> C4["Record actionable findings"]
  end

  subgraph SpecCheck["Spec conformance recipe"]
    S1["Map requirements to criteria"] --> S2["Inspect implementation and tests"]
    S2 --> S3["Collect criterion-level evidence"]
    S3 --> S4["Record pass, gap, or exception"]
  end

  subgraph ImpactReview["Impact review recipe"]
    I1["Identify changed components"] --> I2["Trace dependents and interfaces"]
    I2 --> I3["Assess risks and affected projects"]
    I3 --> I4["Record impacts and mitigations"]
  end

  subgraph ProjectRoutine["Project-specific recipe"]
    P1["Load routine from project process note"] --> P2["Run defined steps and criteria"]
  end

  R5 --> DoneClaim
  C4 --> DoneClaim
  S4 --> DoneClaim
  I4 --> DoneClaim
  P2 --> DoneClaim

  DoneClaim["Subtask owner: set status to done<br/>and post /done with evidence"]
  DoneClaim --> Verify["OMP: review criterion → evidence<br/>→ result → reviewer"]
  Verify --> EvidenceGate{"All subtasks done<br/>and evidence passes?"}

  EvidenceGate -->|No: return work or recover/reassign| InProgress
  EvidenceGate -->|Yes| FinalConfirm["Parent: verification → final-confirmation"]
  FinalConfirm --> OperatorGate{"Operator approves?"}

  OperatorGate -->|No: return for revision| InProgress
  OperatorGate -->|Yes| Completed["Parent: completed"]

  Board["One task ID = one message-board thread;<br/>record handoffs, blockers, and evidence"]
  Board -.-> Intake
  Board -.-> Verify
```
