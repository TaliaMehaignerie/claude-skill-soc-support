# Triage record: <ticket ID>

| Field | Value |
| --- | --- |
| Category | <matrix category key> |
| Severity | <Critical / High / Medium / Low / Informational> |
| Severity basis | <the matrix criterion met, and any modifier applied> |
| Confidence | <high / medium / low>: <one-line reason, per the matrix definition> |
| Affected | <users, hosts, mailboxes> |
| Attacker access now | <yes / no / unknown>, as of <latest relevant UTC timestamp> |

## Summary
<Two or three sentences: what happened, what is still happening, what matters most.>

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| <exact timestamp> | <event, with exact values> | <log:source / ticket:soc_finding / ticket:partner_message / ip_intel> |

## Beyond the SOC report
<Anything found in the logs that the SOC finding did not mention, or "Nothing beyond the SOC report.">

## Ruled out
<What was checked and not found, worded as "the logs we have show no ...".>

## Unknown
<What can't be determined from the data, and what would answer it.>
