<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Prevent payment fraud after a business email compromise

**Use when:** an attacker has had access to a mailbox that handles invoices, payments or vendor communication, especially if mail was forwarded or hidden.

## Steps
1. Work out the exposure window: from the attacker's first successful sign-in until sessions were revoked.
2. Ask the finance team to list every payment made, or scheduled, during the exposure window and in the days after it.
3. Confirm each one with the vendor by phone, using a number from the finance team's own records or a previous invoice, never one from a recent email. Check that the bank details used are the vendor's real ones.
4. If any payment went to an account the vendor doesn't recognize, contact the client's bank immediately and ask them to try to stop or recall it. Speed matters: the chance of recovery drops quickly.
5. In the US, report the fraud to the FBI's Internet Crime Complaint Center (IC3) at ic3.gov, as well as to the bank.
6. Put a hold on any change to vendor bank details until it has been confirmed by phone, and ask for two people to approve unusual payments for the next few weeks.
7. Look at the mail the attacker forwarded or hid (for example, in the folder an inbox rule moved it to) to see which vendors and invoices they know about. Those vendors are the most likely to be impersonated next.
8. Consider telling key vendors and customers that the mailbox was compromised, so they treat unusual requests from it with care.

## What to tell the client
The attacker could read invoice and payment emails, which lets them send a convincing fake request, such as "we've changed banks", inside a real conversation. Until things settle, any change to payment details must be confirmed by phone on a known number. If a payment may already have gone to the wrong account, call the bank today, not tomorrow.

## Caveats
Removing the attacker doesn't undo what they learned: they may still try fraud from a lookalike email address weeks later. Don't promise that money can be recovered; that depends on the banks and how quickly they act. Legal or insurance obligations may apply after a compromise; the client should check with their advisers.
