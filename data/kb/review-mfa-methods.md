<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Review a user's MFA methods

**Use when:** an account has been compromised, or a user approved an MFA prompt they didn't start. Do it after resetting the password and revoking sessions (see `revoke-sessions-and-reset-password.md`).

## Steps
1. In the Microsoft Entra admin center, go to **Entra ID** > **Users** > select the user > **Authentication methods**.
2. Compare each registered method with what the user says they set up: phone numbers, Authenticator app devices, passkeys. Ask the user directly; don't rely on device names, which an attacker can choose.
3. Delete any method the user doesn't recognize. If you're unsure, delete all methods and select **Require re-register MFA**, so the user sets up MFA again from scratch.
4. Check the Entra audit logs for **User registered security info** events on this account since the compromise began. A registration the user didn't make confirms the attacker added a method.
5. Number matching is always on for Microsoft Authenticator push notifications. Additional context, which shows the app and sign-in location in the prompt, has to be enabled by an admin: check it in **Entra ID** > **Authentication methods** > **Microsoft Authenticator**.
6. For accounts that handle money or administration, recommend a phishing-resistant method such as a passkey (FIDO2 security key or passkey in Authenticator) or Windows Hello for Business. These can't be approved on someone else's behalf, even if the user is tricked.

## What to tell the client
MFA worked as designed, but it was talked around: the user was persuaded to give away the approval. Removing unknown methods makes sure the attacker can't approve their own sign-ins. Stronger methods for finance staff would stop this kind of attack, because there is nothing a user can read out or approve for someone else.

## Caveats
Number matching blocks careless approvals but not social engineering: an attacker who phones the user can ask for the number. Additional context helps here, because the prompt shows where the sign-in is coming from. Moving everyone to passkeys takes planning (devices, recovery, staff training), so start with the highest-risk accounts.
