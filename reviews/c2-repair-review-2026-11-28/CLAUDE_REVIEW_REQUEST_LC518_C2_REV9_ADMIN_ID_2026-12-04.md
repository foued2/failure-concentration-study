# Claude review request — Revision 9 administrative-ID resolution

**Revision 9:** `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_SELECTION_PROTOCOL_REV9_DRAFT_2026-12-04.md`  
**Revision 9 SHA-256:** `7a94115155ee728b705bb4c56ddcbbc0f8e0cacc8952c0d928ed61480287bf21`  
**Predecessor:** Revision 8 SHA-256 `19395e45e8a66c76a7298c4716bacb42c6d190e0c3334e4aaaa71535d41bbcf1`

Please inspect the exact bytes in this PR and issue separate scoped verdicts for:
1. Revision 9: `7a94115155ee728b705bb4c56ddcbbc0f8e0cacc8952c0d928ed61480287bf21`.
2. Bounded-search JSON `registry/LC518-R2-C2/search-records/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json`: `c3784f747c231f0a09b1cf4a85ff16afeb6e078a432a6beb5755f4d1496a6639`.
3. Registry-entry proposal `registry/LC518-R2-C2/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json`: `b60d0077df8dba9b7a33463919a89999d93101b6472c51c248c01db2181b53fa`.
4. Owner instruction/context record `registry/LC518-R2-C2/OWNER_AUTHORIZATION_2026-12-04.md`: `16aec585ffe89ba927a112e2386506125abaec388d883495246db719be51f686`.

The proposed change clarifies that only the owner may designate one exact existing inventory token as the initial root. No agent may choose among IDs. It treats the experiment ID as an opaque administrative label, not a security credential, entropy source, scientific seed, or pair-selection input. Therefore CSPRNG provenance is no longer an eligibility condition. The actual C2 seed remains the cryptographically verified drand signature under the unchanged algorithm. Both D7B3 and BEFA are preserved in full in the inventory with the known and unknown facts accurately labelled. BEFA is advanced as the sole proposed root in the owner's 2026-12-04 contextual instruction; no claim is made that its CSPRNG call has been verified.

Please challenge the search scope and limitations, the distinction between format and provenance, the prior D7B3 disposition, the owner-instruction interpretation, and the separation between registry identity and protocol adoption. Confirm that the search record and registry entry contain no protocol path/hash and must be committed together only after separate exact scoped PASS verdicts.

PR #22 remains closed without merge. This proposal starts from live master `2d57c5a33fb1071fe7203f51234dcb36967e19e6`; no old candidate branch is reopened, rebased, cherry-picked, or rewritten. No OAC, lock, production beacon retrieval, pair draw, parent-source construction, solver execution, or scientific claim is authorized by these files.

Separate Stage 2 blockers remain open: **memory enforcement, output capture, and timeout/memory outcome policy**.
