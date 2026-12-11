# Official challenge catalog

Reviewed 2 December 2026. The event directory lists six main tracks, nine challenge providers and 21 published briefs. PS numbers repeat across tracks and startup providers. Identify a brief by its track, provider and PS number. The descriptions below summarize the linked briefs.

[Official track directory](https://www.codered26.xyz/tracks) · [Startup Track directory](https://www.codered26.xyz/tracks/track-6/problems)

The Unisys track page displays an NDA, Unisys ownership of project IP and a restriction on continuing the project after the event. The general rules say teams or rightful owners retain IP. Confirm the applicable written terms and track eligibility with the organizer if choosing Unisys.

[Unisys notice](https://www.codered26.xyz/tracks/track-5/problems) · [Rules and Regulations, §9](https://drive.google.com/file/d/13_zR4bGDjwPU8PPCKhnSlRMRSZaqko2p/view)

## Niveus Solutions

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Verified AI Modernization of Legacy Code](https://www.codered26.xyz/tracks/track-1/problems/ps-1) | Use Gemini in a working workflow for one real legacy module. Supply licensed source, trace output back to source lines, verify it with executable checks, and let a user accept, edit, or reject changes. | Reviewer-accessible repository, reproducible evaluation and working demo, including failures. Compare with a fair baseline and report correctness, effort, time, token use and cost. Use your own API access and tooling in early rounds. Finalist credits are unconfirmed. |
| [PS 02 · AI Incident Investigation for Cloud-Native Systems](https://www.codered26.xyz/tracks/track-1/problems/ps-2) | Use Gemini to help an on-call engineer investigate reproducible microservice faults. Cite specific telemetry, show uncertainty, and require explicit human approval for system changes. | Provide the app, documented fault scenarios, an evaluation script and a live or recorded demo. Compare with a baseline on the same conditions, report missed diagnoses and cost, and use only team-owned test environments and permitted telemetry. The suggested 10 faults across 3 types is illustrative. |

## Cassette Labs

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · The Autonomous Hospital Receptionist](https://www.codered26.xyz/tracks/track-2/problems/ps-1) | Build a live multilingual voice receptionist with persistent journey state, approved hospital knowledge, realistic tool integrations and a staff dashboard. Support English and at least one Indian language. Clinical risks go to staff, who receive the call context and the reason for escalation. | Demo new-patient booking, returning-patient rescheduling and urgent escalation. Submit architecture, product brief and results over at least 50 scenarios. Rubric: journey 25%, conversation 20%, safety 20%, integration 15%, reliability 10%, product experience 10%. Mock hospital systems are allowed. |

## Agnes AI

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · AI for Science and Physical AI](https://www.codered26.xyz/tracks/track-3/problems/ps-1) | One open challenge. Use Agnes in a product for one scientific, engineering or physical-world task with traceable evidence, independent checks and human review. Suggested areas include chip design verification, numerical operator optimization, literature-based protein research support and simulated disaster-response planning. | Provide accessible code, reproducible baseline comparison and demo with failure handling. Report correctness, time and cost as relevant. Use available free APIs in early rounds. The brief says the 10 Agnes finalists receive $10 per registered member, on individual accounts. |

## XP Robotics

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · World Model Based Robotic Sorting](https://www.codered26.xyz/tracks/track-4/problems/ps-1) | Use a LeRobot leader/follower setup or approved equivalent to sort three colored cubes. An action-conditioned learned model must influence motion choices. Show predicted-versus-actual outcomes and keep the physical setup supervised and safe. | Physical demo, checkpoint, data and logs. Run 25 scored trials across five conditions and 10 paired prediction-disabled comparisons. Rubric: sorting 25 points, generalization 25, world model 25, reproducibility 15, explanation 10. |
| [PS 02 · Human Video to Humanoid Skill Adaptation](https://www.codered26.xyz/tracks/track-4/problems/ps-2) | Turn newly recorded human sorting video into feasible humanoid training supervision in Isaac Sim/Lab, adapt an approved GR00T checkpoint, and trace how human-derived data affects the resulting policy. | Deliver pipeline, checkpoint, lineage and logs. Test 30 held-out episodes and provide matched ablation with at least 10 held-out seeds. Rubric: video pipeline 25 points, training 20, sorting 30, robustness 15, reproducibility 10. |

## Unisys

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Intelligent Knowledge Graph Visualization](https://www.codered26.xyz/tracks/track-5/problems/ps-1) | Give technical and nontechnical users natural-language exploration of a live Neo4j graph with abstraction, navigation and impact analysis. | Working interactive prototype. Rubric: experience 25%, visualization 25%, implementation 20%, AI 15%, practical usability 15%. |
| [PS 02 · Next-Generation Interactive Code Visualization Platform](https://www.codered26.xyz/tracks/track-5/problems/ps-2) | Generate navigable architecture, dependency and execution views from source, with AI-assisted questions, two-way source navigation, export and extensible language support. | Working prototype and source/AI demo. Rubric: experience and innovation 30%, accuracy 25%, navigation 20%, AI 15%, extensibility 10%. |
| [PS 03 · Quantum-Readiness Network Map](https://www.codered26.xyz/tracks/track-5/problems/ps-3) | Rank supplier-network readiness for post-quantum migration under incomplete information. Show confidence, dependencies and prioritization in a view legible to nonexperts. | Working assessment prototype evaluated for risk ranking, handling uncertainty, prioritization and clarity. |
| [PS 04 · GrammaForge](https://www.codered26.xyz/tracks/track-5/problems/ps-4) | Use a formal grammar, semantic rules and 5–20 seed programs to generate diverse instruction–response training pairs for a proprietary-language model. Check coverage and validate output with a reference parser. | Show the generation pipeline, coverage and architecture. Evaluation covers validity, diversity, fine-tuning readiness and reuse. Preserve source confidentiality. |
| [PS 05 · BenchForge](https://www.codered26.xyz/tracks/track-5/problems/ps-5) | Generate contamination-resistant instruction-to-code evaluations from a language spec, semantic rules and seed programs. Cover the grammar, vary difficulty and validate reference solutions. | Deliver generator source, one-command reproduction, generated tasks, scoring harness and coverage report. Evaluation covers accuracy, task discrimination, reproducibility and held-out variation. |
| [PS 06 · Use Shor’s Algorithm to break Weak Cryptographic Algorithms](https://www.codered26.xyz/tracks/track-5/problems/ps-6) | Educational quantum-computing demonstration for small composites and a scaled-down RSA example. | Present the toy demonstration and discuss its impact and scalability. |
| [PS 07 · Credit Card Fraud detection using Quantum Machine Learning](https://www.codered26.xyz/tracks/track-5/problems/ps-7) | Evaluate a hybrid classical–quantum model for imbalanced transaction data, including dimensionality reduction and a selected quantum technique. | Deliver working code, comparative performance, circuit diagnostics and a deployment roadmap. The brief’s dataset-size and fraud-rate figures are contextual. |
| [PS 08 · Adaptive AI-Powered Training Plan Generator](https://www.codered26.xyz/tracks/track-5/problems/ps-8) | Turn dispersed engineering training material into a tailored learning path. Identify prerequisites, exercises and time estimates, then adapt the sequence to each learner’s capacity. | Include assessment and spaced repetition. The published brief sets the feature scope without a separate deliverables or scoring section. |
| [PS 09 · Sustainable Smart Campus Operations](https://www.codered26.xyz/tracks/track-5/problems/ps-9) | Combine occupancy, schedules, equipment, weather and power inputs to forecast waste and optimize operations while preserving the student and faculty experience. A digital twin is optional. | Show forecasting, optimization and a dashboard. Rubric: understanding 15%, innovation 20%, implementation 25%, impact 20%, responsible AI/security/privacy 10%, demo and scalability 10%. |
| [PS 10 · MindMom AI](https://www.codered26.xyz/tracks/track-5/problems/ps-10) | Prototype private postpartum depression screening using questionnaires and text or voice check-ins, with clinician review, a user dashboard and escalation. Wearable sensing is optional. | Deliver prototype, risk model, clinician dashboard, escalation, ethics and privacy plan, FHIR integration approach, demo, pitch, pilot and test evidence. Published scoring covers innovation 20%, feasibility 20%, impact 20%, technical quality 15%, ethics/privacy/safety 15%. The displayed weights sum to 90%. |

## Startup Track · Think Robotics

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Customer Knowledge Graph](https://www.codered26.xyz/tracks/track-6/think-robotics/problems/ps-1) | Unify fragmented B2B account records for mobile account briefs, territory queries, lead discovery and next-need signals. Make identity merges, source conflicts and confidence inspectable. Use synthetic internal data and private deployment. | Round 1 PPT/video demonstrates one workflow. Round 2 answers a live panel query. Finale shows all four workflows on conflicting data and reports match and false-merge rates. |

## Startup Track · MyStartupWave

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Catalog Genius](https://www.codered26.xyz/tracks/track-6/mystartupwave/problems/ps-1) | Create product-faithful images and editable listings from minimal input. Explain authenticity predictions. Support Shopify and WooCommerce export through APIs or official CSV formats. | Demo at least three listings across categories, judge-supplied images and one live store export. Targets include under 60 seconds per generated listing, under 5 seconds for analysis, ≥85% hidden-set accuracy and ≤10 percentage-point degradation under the specified image edits. |
| [PS 02 · HyperSpeed Quick Commerce](https://www.codered26.xyz/tracks/track-6/mystartupwave/problems/ps-2) | Improve one part of the ordering or logistics workflow in a reproducible city-zone simulation with a live dashboard and customer ETAs. Compare on the same day including a surge and a disruption. | Target ≥15% lower mean delivery time or ≥20% higher on-time rate with no cost-per-order increase. Keep decisions under 2 seconds at 500+ active orders and ETA mean absolute error below 2 minutes. Respect rider workload and safety limits. |

## Startup Track · Sahasranshu Technologies

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Space Domain Awareness](https://www.codered26.xyz/tracks/track-6/sahasranshu-technologies/problems/ps-1) | Prototype low-Earth-orbit object tracking and collision-risk decision support by combining LiDAR, optical and radar signals, with uncertainty and an on-premises operator view. | Deliver prototype, command dashboard, predictive report and evaluation covering tracking, anomalies, uncertainties and false-alert reduction against a baseline. |

## Startup Track · Galent

| Official brief | Product scope | Deliverables and evaluation |
| --- | --- | --- |
| [PS 01 · Building a Cost-Efficient AI-Powered HR Assistant](https://www.codered26.xyz/tracks/track-6/galent/problems/ps-1) | Start with reimbursement under assumed HR policies. Multi-turn context and RAG are required. Measure costs across inference, embedding, vector storage, retrieval, reranking, context, ingestion and infrastructure. | Show working conversations, per-query cost accounting, savings against an unoptimized RAG baseline, and a quality report demonstrating grounded accuracy is maintained. |
