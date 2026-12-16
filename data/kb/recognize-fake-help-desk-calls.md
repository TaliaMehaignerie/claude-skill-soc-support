<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Recognize fake help-desk calls

**Use when:** a user reports, or admits, that someone claiming to be IT or the help desk asked for an MFA code, a number on screen, a password, or to install software. Also use it to brief staff after any account compromise.

## Signs of a fake call
- It comes soon after a burst of unexpected MFA prompts, and the caller offers to "fix" them.
- The caller asks for an MFA code, the number shown on a sign-in screen, or a password.
- The caller asks the user to install a remote-access tool or visit a website.
- There is pressure to act now ("your account will be locked").
- The caller knows real names, such as the MSP's name or a manager's. This proves nothing: those details are easy to find.

Caller ID can be faked, so a familiar number isn't proof either.

## Steps
1. If the user gave the caller a code, number or password, treat the account as compromised: reset the password and revoke sessions immediately (see `revoke-sessions-and-reset-password.md`).
2. Find out what else the caller asked for or was given, such as remote access, and whether they called anyone else at the client.
3. Send all staff a short warning (see below).
4. Agree a simple way for staff to check a call is real, such as hanging up and calling the help desk back on the number they already know.

## What to tell the client
A short message for staff: "Our IT help desk will never ask you for a sign-in code, the number on your screen, or your password. If anyone calls asking for these, hang up and call us on the usual number. If you've already shared one, tell us straight away; you won't be in trouble."

## Caveats
Don't blame the user. These calls are made to be convincing, and a user who reports quickly limits the damage; a user who fears blame may say nothing next time. Training helps, but the lasting fix is MFA that can't be read out or approved for someone else (see `review-mfa-methods.md`).
