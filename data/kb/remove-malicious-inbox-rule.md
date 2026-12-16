# Remove a malicious inbox rule

**Use when:** an attacker has gained access to a user's email and established a persistence mechanism: creating a malicious inbox rule.

## Steps
0. Make sure the user's sessions have been revoked first (see `revoke-sessions-and-reset-password.md`). If the attacker is still signed in, they can recreate the rule as soon as you remove it.
1. Open Exchange Online PowerShell and connect with an account that has an Exchange admin role: `Connect-ExchangeOnline -UserPrincipalName <your admin account>`
2. Use the `Get-InboxRule` cmdlet to retrieve all rules for the affected user, including hidden ones, with the details you need to judge them:
   `Get-InboxRule -Mailbox <user email> -IncludeHidden | Format-List Name,Description,Enabled,ForwardTo,ForwardAsAttachmentTo,RedirectTo,MoveToFolder,MarkAsRead,DeleteMessage,SubjectOrBodyContainsWords`
   The default output shows little more than each rule's name, so always ask for these fields.
3. Identify any malicious rules. Look for rules that forward email to an external or unknown address, move mail to an unused folder (such as RSS Feeds), mark messages as read, delete messages, use conditions based on keywords such as 'invoice', 'payment' or 'bank details', or have a meaningless name. Be most suspicious when several of these appear together: a rule that only moves newsletters to a folder is normal.
4. If possible, verify with the user whether or not a rule was created by them.
5. Record the full details of each malicious rule before removing it: name, conditions, actions and any forwarding address. A copy of the step 2 output is enough. The forwarding address is what you'll search for to find out what was sent.
6. Use the `Remove-InboxRule` cmdlet to remove the rule: `Remove-InboxRule -Mailbox <user email> -Identity "<rule name>"`
7. Run the step 2 command again to confirm the rule is gone.
8. Check the mailbox's own forwarding settings, which work separately from inbox rules:
   `Get-Mailbox -Identity <user email> | Format-List ForwardingSmtpAddress,ForwardingAddress,DeliverToMailboxAndForward`
   Both forwarding fields should be empty unless the client set them up on purpose.
9. To find out what may already have left, run a message trace in the Exchange admin center for mail sent to the forwarding address you recorded in step 5.

## What to tell the client

What the malicious rules did, what information the attacker has already gained, and a summary of other steps that need to be taken to secure their account. Tell them to check the folder the rule moved mail into: vendor replies or payment questions they never saw may be waiting there. Warn them to verify any request to change bank or payment details by phoning the sender on a number they already have, not one from the email. Don't tell them nothing was taken unless the message trace shows it.

## Caveats
Emails that the attacker already forwarded can't be recalled. A password change is insufficient to secure the account; sessions also need to be revoked, before the rule is removed. Though this same process can be done from the user's side, the attacker can create hidden rules only detectable using admin access. Attackers often compromise more than one account, so check other mailboxes too, especially finance. Outlook menus differ between the classic, new and web versions; the PowerShell steps above work the same for all of them.
