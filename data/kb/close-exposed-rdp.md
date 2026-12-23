<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# RDP exposed to the internet: brute force and closing the exposure

**Use when:** a computer that accepts Remote Desktop (RDP, port 3389) from the internet is seeing failed logons, or a logon has succeeded from an address that was guessing passwords.

## Steps
1. **Separate background noise from an attack.** Any RDP port open to the internet gets a few failed guesses a day from scanners. A single IP making hundreds of failures (event 4625) in a short time is a brute-force attack. Status `0xc0000064` means the username doesn't exist; `0xc000006a` means it does and the password was wrong, so watch which accounts get the second.
2. **Check for a success from the attacking IP.** Look for event 4624 from the same IP, especially logon type 10 (RemoteInteractive: an RDP session). Check the times: a success can come after an alert or report was written.
3. **If there's a success, escalate to Tactical Response** (High under the matrix). Then check what the session did: processes (4688), new local accounts (4720), accounts added to groups such as Administrators (4732), and services or scheduled tasks created.
4. **Compare with legitimate users of RDP.** If a vendor or staff member connects over RDP, note their usual IP and times. A success with their account from a different IP is the attacker using a guessed password, not the vendor.
5. **Contain, once Tactical Response agrees:** disable or reset the compromised account, remove any account the attacker created, and close the exposure (below).

## Closing the exposure when someone needs RDP
RDP shouldn't be reachable from the whole internet. Ways to keep access for people who need it:
- **VPN:** users connect to the VPN first, then to RDP inside the network. Remove the port forward.
- **Allow list:** if a vendor connects from fixed addresses, restrict the firewall rule to those addresses only.
- **Remote Desktop Gateway** with MFA, or the vendor's own remote-support tool approved by the partner.

## Also check
- **Account lockout policy** on the computer (Local Security Policy > **Security Settings** > **Account Policies** > **Account Lockout Policy**). Without a lockout threshold, guessing can go on indefinitely.
- **Strong, unique passwords** on every local account, especially shared vendor accounts.
- **Tell the vendor** if their account was used: they may use the same password elsewhere.

## What to tell the partner
Most failed logons on an exposed server really are noise, so don't dismiss their instinct. Show the difference: one address, hundreds of attempts, and the success that followed. Recommend closing the exposure in a way that keeps the vendor working.

## Caveats
Removing the attacker's account and changing the password doesn't prove the computer is clean: an intruder with administrator access can hide other ways back in. That's why Tactical Response investigates before the case is closed.
