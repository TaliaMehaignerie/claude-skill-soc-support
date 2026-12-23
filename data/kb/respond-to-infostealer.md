<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Respond to an infostealer

**Use when:** malware that steals browser data (an infostealer) ran on a computer, even if it was quarantined quickly, or when an account is used from a new place with no MFA prompt after such an alert.

## Why a clean scan isn't the end
An infostealer's job takes seconds: it copies the browser's saved passwords and session cookies and sends them out. Quarantining the file and a clean scan afterwards stop it running again, but they don't undo what was already sent. A stolen session cookie *is* a signed-in session: whoever holds it can use the account without the password or an MFA prompt, until the session is revoked.

## Steps
1. **Build the timeline on the computer.** Use event 4688 to find the installer, its parent process and what the malware started (often from `AppData`), and any commands that touched browser data, such as files named `Cookies` or `Login Data`. Use event 5156 for the outbound connection and enrich the IP.
2. **Look for the stolen data being used.** In the sign-in logs for every user of that computer, look for sign-ins from new IPs where MFA was "satisfied by claim in the token" rather than prompted, or with a session ID that started before the infection. Check the audit log for what the session did: file downloads, mailbox searches, inbox rules.
3. **Escalate to Tactical Response** when the logs show stolen data in use: the compromise now spans an endpoint and an identity. Send the full timeline, from the infection to the latest use.
4. **Revoke the user's sessions and reset the password** (see `revoke-sessions-and-reset-password.md`). Do both together: a reset alone doesn't reliably end a stolen session, and revoking alone leaves any saved password the stealer took usable.
5. **Change every password saved in the browser on that computer,** not only the Microsoft 365 password: banking, vendor portals, line-of-business software, personal accounts. The user's password manager or browser settings list them.
6. **Rebuild the computer** or follow Tactical Response's advice on it. A quarantine plus a clean scan doesn't prove nothing else was left behind.
7. **Review what the session reached.** List downloaded files and searched mail, and tell the client which sensitive data (bank details, personal information) may have left.

## What to tell the client
The password and MFA did their jobs; the attacker didn't need either, because they copied a session that was already signed in. Explain that this is why revoking sessions matters more than the password reset, and why every saved password needs changing.

## Caveats
Look past the first alert: stolen cookies are often sold and used days later, from an IP near the victim to look ordinary. A local residential IP is not proof it's the user; history, browser and the user's own account of their time decide it. For the future, Conditional Access policies that require a compliant device or token protection make stolen cookies much harder to reuse.
