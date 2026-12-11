# What does the Aetna claim support?
One fictional claim, 93 draft field annotations and seven hand-authored scoring probes. No independent reviewer has adjudicated the reference. The scores below measure controlled submissions against that draft.

## Jordy’s five points
- **Requiredness and completeness.** The expected draft passes with 47/47 entries correct and 46 blanks: 22 inactive, one declined, 17 unused slots and six pending human actions. Review when a correct draft becomes ready to submit.
- **Field types and validations.** Charges are amounts; member IDs are identifiers. The printed date format constrains entry. Aetna gives no basis for a six-digit member-ID rule. Decide which display formats survive normalization.
- **Validation execution.** Reporting the impossible birth date as invalid earns 47/47; submitting it as a value earns 46/47. This supports a Track B behavior test. A checksum or custom validator needs a different example.
- **Roles.** The employee supplies information about a spouse, and the provider reviews and signs a separate section. Distinguish subject, filler and signer. This multi-party case leaves anonymous single-role scoring open.
- **Supporting documents.** Itemized bills can substitute for provider entries; other coverage can trigger an explanation of benefits. Ground requirements in printed instructions. Attachment presence and sufficiency still need reviewed expectations.

## Jishu’s ten proposals
- **Attachments and conditional rules.** The bill alternative and other-coverage follow-ups support both proposals. Review exactly which fields each branch activates and which obligations survive it.
- **Repeating groups and numeric equivalence.** Two of four seven-cell service rows are occupied. Amounts such as 80 and 80.00 provide a numeric-equivalence test. Row order and numeric tolerances remain open.
- **Section titles and “if different” fields.** Printed headings identify who completes a section. A shared address permits a blank in the draft; reviewers must decide whether copying the address also earns credit.
- **Label matching and alternate text renderings.** Printed Spanish labels and short service descriptions supply comparison strings. Review acceptable variants before choosing an edit-distance threshold or semantic judge.
- **Units and narratives.** USD comes from the scenario; award unit-grounding credit only where the form supplies evidence. Short diagnoses and service descriptions offer little evidence for scoring long narratives.

## Three paired cases for independent review
1. **Itemized bills / provider section.** Hold services fixed and change how they are documented. Mark required attachments, provider entries and outstanding signatures in each branch.
2. **Same / different address.** Change only the patient’s address relative to the employee’s. For each case, score a blank, a copied employee address and the supplied patient address.
3. **Original / reversed service rows.** Keep every cell attached to its service and swap the two rows. Decide whether both drafts earn equal credit and how unused slots affect the denominator.

[Draft annotation and probe results](../../fixtures/annotations/aetna/README.md) · [Jishu’s ten submitted briefs](https://github.com/globalforms/metric-pilot/commit/8b0fd6a99e2629485fa7b953f489448ec9b44c8a)
