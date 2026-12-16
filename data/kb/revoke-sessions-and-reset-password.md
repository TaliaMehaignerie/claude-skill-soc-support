<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Revoke sessions and reset a password

**Use when:** a user's Microsoft 365 account is compromised, or an attacker may still be signed in. Do this before any other cleanup, such as removing inbox rules.

## Steps
1. Sign in to the Microsoft Entra admin center with an account that has at least the User Administrator role.
2. Optional but safest: block the account from signing in while you clean up (**Users** > select the user > **Edit properties** > **Settings** > clear **Account enabled**). This stops the attacker signing back in between steps.
3. Reset the password (**Users** > select the user > **Reset password**). Use a temporary password and require a change at next sign-in.
   If the account is synced from on-premises Active Directory, reset it there instead, or the old password may come back at the next sync.
4. Revoke sessions (**Users** > select the user > **Revoke sessions**), or in PowerShell with the Microsoft Graph module:
   `Revoke-MgUserSignInSession -UserId <user email>`
   This signs the user out everywhere, on every device, including the attacker's.
5. Review the user's MFA methods before unblocking the account (see `review-mfa-methods.md`). An attacker may have registered their own.
6. Unblock the account and give the user the temporary password by phone or in person, never by email to the mailbox that was compromised.
7. Check the user's sign-in logs over the next day for any further successful sign-ins from the attacker's IP addresses.

## What to tell the client
The user has been signed out of everything and needs to sign in again on each device with a new password. Explain why: the attacker was using a session that stayed valid even after the original sign-in, and signing everyone out ends it. A password change on its own would not have done that.

## Caveats
Revoking sessions invalidates refresh tokens and session cookies, but an access token already issued can keep working for a short time, up to about an hour, in apps that don't support Continuous Access Evaluation. Exchange Online, SharePoint and Teams do support it, so mail access usually ends within minutes. Reset the password and revoke sessions together: resetting alone leaves existing sessions working, and revoking alone lets the attacker sign in again with the old password.
