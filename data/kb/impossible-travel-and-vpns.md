<!-- DRAFT by Claude for the author to review and rewrite in their own words. Follows the author's named-location decision (2026-12-21). -->
# Impossible travel alerts and VPNs

**Use when:** an alert says one account signed in from two places too far apart to travel between in the time, and you need to decide whether it's an attacker or something innocent, most often a VPN.

## Steps
1. **Enrich both IPs.** A `vpn` tag, or an organization that is a VPN service, is the most common innocent explanation. A `hosting` tag with no history is more worrying, because attackers rent servers.
2. **Check the user's history with each IP.** Query the sign-in logs for the user and each address over the whole period the logs cover. An address the user has signed in from many times, on many days, alongside ordinary work, points to a VPN they use. Note how far back the logs go and say so: "in the 30 days of logs we have", not "for months", unless someone has told you that.
3. **Check no one else uses the address.** Query the same IP without the user filter. If other accounts in the tenant use a commercial VPN address, that is still normal; if an address appears only in the alert, look harder.
4. **Compare the two sign-ins.** Same device and browser (user agent), MFA satisfied by the existing session, and ordinary activity afterwards all point to one person switching networks. A different browser or operating system, a new MFA method, or a burst of unusual activity (inbox rules, bulk downloads, password changes) does not.
5. **Look for signs of compromise anyway.** Check the audit log for new inbox rules, forwarding, MFA registrations and unusual file access around the alert. A false positive should come with a quiet audit log.
6. **Decide and say how confident you are.** If the history explains it and nothing else is unusual, treat it as a likely false positive (Low). Ask the partner to confirm with the user that they use a VPN; the conclusion rests on logs, and the user can settle it.
7. **Note it on the client's record**, so the next analyst recognizes the VPN. If the same false positive keeps recurring, send it to Detection Engineering as feedback.

## Is a password reset needed?
Not when the evidence explains the alert: resetting and signing a user out costs them time and fixes nothing. Recommend a reset and revoking sessions if the user doesn't recognize the VPN, if anything in step 4 or 5 looks wrong, or if the user asks for it.

## What to tell the client
The alert is a safety check doing its job: VPNs make a computer appear to be somewhere else, so a user who connects through one can seem to jump across the world in minutes. Say what the logs show (the same device, the address seen many times before, nothing unusual afterwards), say how far back you looked, and ask them to confirm with the user.

## Optional: fewer alerts in future
If the client wants these alerts to stop, suggest a **company VPN with dedicated addresses**. Addresses the client controls can safely be added in Microsoft Entra as a trusted named location (Entra admin center > **Entra ID** > **Conditional Access** > **Named locations**). Alternatively, the user can turn the VPN off when using Microsoft 365.

## Caveats
Don't mark a commercial VPN's addresses as a trusted named location. Its servers are shared by every customer of the service, attackers included, so trusting them would lower alerts for anyone using that VPN, against every account in the tenant. Also, an attacker can use a VPN too: history and behavior decide the case, not the VPN tag alone.
