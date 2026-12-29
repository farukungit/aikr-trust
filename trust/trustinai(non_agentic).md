# Trust in AI (non-agentic)

*Open for contributions from AI KR CG participants. Open for consultation.*

*Part of the AI KR CG trust work. Main document: [The Knowledge Representation of the Trust Layer](kroftrust.md). Task force: [Trust KR Task Force](trust-kr-taskforce.md).*

## Purpose

Knowledge representation for trust (KRT) in the AI KR CG covers trust in AI in general: AI systems, machine learning models, large language models and AI agents. Most of the trust folder so far addresses the agentic layer, where agents act for a principal and verify one another's identity and authority at runtime. This file is the place for trust in AI systems that do not act as agents: a model used directly, a classifier inside a product, an LLM answering a person, a system whose outputs people rely on without any delegation of authority.

## Scope of the first contribution

The first contribution looks at one kind of failure: people relied on a model because of how it scored in an evaluation, and the evaluation did not support that reliance. The model was not attacked and nothing about it was falsified. The evaluation held something fixed that changed once the model was in use, or the people relying on it saw only the developer's own figures. The cases below are published, and each one names what a trust record would have needed to show.

## Three things a record keeps apart

The discussion on public-aikr in December 2026 (thread "[trust-kr] Offer to work on Trust in AI (non-agentic)") supported keeping three facts separate in a trust record. Kenne Ives proposed the separation for agents and tools, Stephen D. Smith added that a checker's signature is evidence about the check and does not authorise the thing checked, and Larry Lewis suggested the same separation for this file. The reading of "what was checked" for models, in item 1, is also Stephen D. Smith's. The wording for the report is being settled in aikr-trust issue #27. For a model that is not an agent, the three facts read as follows:

1. **What was checked:** the exact model version, and the evaluation basis: the data, what the evaluation held fixed, what it never varied, and when it was last run against data built to break a known shortcut.
2. **Who checked it:** the party that ran the evaluation and reported the result.
3. **Who answers for the model in use:** the party or parties that answer for it, and in what role. When that is not known, the record says so and does not infer it from the first two.

Who that party must be is still open. Stephen D. Smith suggested on the list that it is whoever put the model into use. Issue #27 lists the question as not settled, and it is planned for the call on 26 January 2027.

## Cases

### NA-01 A pneumonia classifier that could tell which hospital an image came from

Zech J. R., Badgeley M. A., Liu M., Costa A. B., Titano J. J., Oermann E. K. (2018). Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: A cross-sectional study. *PLoS Medicine* 15(11): e1002683. https://doi.org/10.1371/journal.pmed.1002683

- **What happened:** CNNs trained to detect pneumonia on chest radiographs from one or two hospital systems were tested on held-out images from the same systems and on images from other systems. Internal performance was better than external performance in 3 of 5 comparisons. A model trained jointly on two systems reached an internal AUC of 0.931 and an external AUC of 0.815.
- **Why the evaluation misled:** a CNN could identify the source hospital of an image with 95.6% to 99.98% accuracy, and pneumonia prevalence differed sharply between the hospitals (34.2% in one, about 1% in the others). A model that ignored the images and used only each hospital's prevalence reached an AUC of 0.861 on the joint test set.
- **What a record would have needed:** that the internal test set shared sites, devices and prevalence with the training set (held fixed), that it had no images from any other hospital system, and the external result once there was one.

### NA-02 COVID-19 detectors that learned how the data was collected

DeGrave A. J., Janizek J. D., Lee S.-I. (2021). AI for radiographic COVID-19 detection selects shortcuts over signal. *Nature Machine Intelligence* 3: 610–619. https://doi.org/10.1038/s42256-021-00338-7

- **What happened:** models that scored well at detecting COVID-19 on chest radiographs relied on features of how and where the images were collected, rather than on signs of the disease, and performed worse on data from other sources.
- **Why the evaluation misled:** the positive and negative examples came from different sources, so the source itself predicted the label in the test data as well as in the training data.
- **What a record would have needed:** whether the label could be predicted from the data source alone, and whether the model had been run on data where source and label are not linked. The authors warn that testing on external data is not enough by itself, because a shortcut can also hold at a new hospital. They call for explainable AI as well as external validation.

### NA-03 A deployed sepsis model whose independent result differed from the developer's

Wong A., Otles E., Donnelly J. P., Krumm A., McCullough J., DeTroyer-Cooley O., Pestrue J., Phillips M., Konye J., Penoza C., Ghous M., Singh K. (2021). External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients. *JAMA Internal Medicine* 181(8). https://doi.org/10.1001/jamainternmed.2021.2626

- **What happened:** a proprietary sepsis prediction model widely implemented in US hospitals was evaluated on 38,455 hospitalizations at one academic health system. The AUC was 0.63. The developer's documentation reported 0.76 to 0.83. At a score threshold of 6, the model missed 67% of the patients with sepsis and alerted on 18% of all hospitalizations.
- **Why the evaluation misled:** the figures hospitals had came from the developer. The independent result, on a population where the model was in use, was much lower.
- **What a record would have needed:** who ran each evaluation (developer, developer with co-authors, or an independent party), on which population, at which threshold, and who answers for the model at each hospital that switched it on.

## A first list of dimensions

Each dimension names something a trust judgement about a non-agentic model rests on. The list is a starting point for discussion, not a schema.

| # | Dimension | What the record states | Case |
|---|---|---|---|
| D1 | Model identity | The exact model version or digest that was evaluated, and the date. A result for one version says nothing about the next. | all |
| D2 | Evaluation data | The data the result was measured on: source, sites, period and population. | NA-01, NA-03 |
| D3 | Held fixed | Factors that were the same in the training and test data, such as site, device, collection protocol or label prevalence. They may vary inside the data, but in the same way in both parts. Example: in NA-02 the link between source and label was the same in both. | NA-01, NA-02 |
| D4 | Never varied | Factors that had only one value in the whole evaluation, so the result cannot speak to other values. Example: the independent evaluation in NA-03 was run at one health system. | NA-03 |
| D5 | Shortcut check | Whether the model was run on data built so that a known shortcut no longer predicts the label, with the result (`holds`, `does not hold`, `undetermined` or `not performed`) and the date it was last run. A good result on external data does not answer this by itself. | NA-01, NA-02 |
| D6 | Who ran the evaluation | The party that ran it and reported it, and whether it is the developer or independent of the developer. | NA-03 |
| D7 | Conditions of use | The population and threshold in use, compared with those in the evaluation. | NA-03 |
| D8 | Who answers for the model in use | The party or parties that answer for it, and in what role, or `unknown`. | NA-03 |

D1 to D5 are "what was checked", D6 is "who checked it" and D8 is "who answers for the model in use". D7 links the first to the third: it is where the conditions that were checked meet the conditions of use.

## Relation to UC-10

[UC-10](trustusecases.md) (physical evidence that is signed but no longer true) asks for the date a plausibility check was last run against an input built to make it fail, and for the check's result to be `holds`, `does not hold`, `undetermined` or `not performed`. D5 is the same field for a model: a shortcut check that has never been run against a case built to break it gives no evidence that it would catch the shortcut. In UC-10 the evidence drifts away from the physical world after it was signed. In the cases here, the result never covered the conditions of use. The [UC-10 test set](uc10-drift-v0/) shows how such a field can be checked against expected results.

## First notes on KRT for non-agentic systems

- **Carry over as they are:** `krt:Artefact` and `krt:ArtefactIntegrity` ("the artefact is the right version") for D1. `krt:SelfAsserted` and `krt:ThirdPartyAttested` distinguish a developer's own figures from an independent evaluation. `krt:Unknown` for D8 when no answerable party is named.
- **Need a different reading:** `krt:RelyingParty` is the clinician, institution or person who acts on the model's output, and `krt:Operator` is whoever runs the model, who may not be the party that answers for its use. Three more terms change as follows:
  - `krt:Verdict` is defined as a signed finding. Published evaluations like the ones above are not signed records, so the term would have to cover an unsigned published result, or apply only once the party that ran the evaluation (D6) signs it.
  - `krt:Responsibility` is defined as a named party answering for an action. Here the party answers for a model in use, over a period and not for one action (D8).
  - `krt:AccountabilityRecord` states who answers for an action. Here it would state who answers for a model in use, and in what role (D8).
- **Do not apply:** `krt:Principal`, `krt:Mandate` and `krt:Delegation`, since no authority is delegated to the model.
- **Missing:** a way to describe the evaluation data and what it held fixed or never varied (D2 to D4), and a dated result for a check run against an input built to make it fail (D5). The closest existing term is `krt:stopChannelTested`, a date on which a control was tested.

## Contributions we would like to see

- **Cases.** Documented incidents or worked scenarios in which someone relied on a model, its data, its evaluation results or its outputs, and the basis for that reliance was missing, wrong or impossible to check. Cite the source for each case.
- **Dimensions of trust.** Proposals for what a trust judgement about a non-agentic system rests on, each named, defined in plain language and illustrated with a case.
- **Vocabulary.** Terms with definitions and sources, including terms that mean different things in agentic and non-agentic use.
- **Readings of KRT.** Comments on the [KRT skeleton](https://w3c-cg.github.io/aikr-trust/trust/krt.html) for systems that are not agents: which classes and properties carry over as they are, which need a different reading, and what is missing.
- **Mappings.** Alignment between KRT and existing model documentation and evaluation schemas, model cards among them.
- **Reuse of the trust-layer note.** Views on which sections of [kroftrust.md](kroftrust.md) hold outside the agentic layer. Integrity and availability of artefacts (§3.1), staleness bounds (§3.2), comparison semantics (§4.1), evidence resolution (issue [#10](https://github.com/w3c-cg/aikr/issues/10)), oversight records (PR [#15](https://github.com/w3c-cg/aikr/pull/15)) and key and evidence states (PR [#25](https://github.com/w3c-cg/aikr/pull/25)) are candidates.
- **Related work.** Pointers to groups, standards and published research on trust in models and their outputs, so that this work aligns with them and does not duplicate them.

## Earlier CG work to build on

Listed in the [AIKR CG artefact inventory](https://w3c-cg.github.io/aikr/inventory/): the model of systemic bias (2020), feedback to NIST on explainability principles (2020), the eGovernance guideline for trustworthy AI systems (2020), the W3CAIKRCG model cards on Hugging Face (2024), reliability engineering terms for trustworthy AI (2025), the digital forensics model card specification (2026) and the AI Act high-risk classification glossary (2026).

## How to contribute

- Open an [issue](https://github.com/w3c-cg/aikr/issues) or a pull request against this file in the `trust/` folder.
- Or post to public-aikr@w3.org with `[trust-kr]` in the subject.
- Contributors need their GitHub and W3C accounts linked so the IPR check passes.
- Contributions are acknowledged by name in this file and in the Trust KR task force table.

## Contributors

- Faruk Musa: scope, cases NA-01 to NA-03, the first list of dimensions and the KRT notes (December 2026).
- Kenne Ives, Stephen D. Smith and Larry Lewis: the three-part separation, from the public-aikr discussion (December 2026).
- Stephen D. Smith: the reading of "what was checked" for models, from the same discussion.

Anyone who wants to lead this work item is invited to contact the chair to agree its scope.TBC
