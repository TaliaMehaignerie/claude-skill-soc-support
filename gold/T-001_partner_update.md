Hi Ryan,

Thanks for the update. This is a critical security incident and the attacker is still in the account. Since the initial report, the attacker signed back in at 2:15am Central using the same session, without needing an MFA prompt. 

Please act on the following as soon as possible.

Here are the steps in order to secure Jordan's account:
1. Revoke all of Jordan's active sessions
2. Reset their credentials and review their MFA methods, as the attacker may have registered their own.
3. Using Exchange Online PowerShell with an admin account, identify any malicious inbox rules and record the full details of each malicious rule before removing it: name, conditions, actions and any forwarding address. 
4. Remove the malicious inbox rules and check the mailbox's forwarding settings. The forwarding fields should not contain any unknown or external emails. 
5. Warn finance to verify that the vendor payments went to the real vendors. Have them phone the vendors on known numbers. Also warn them to watch out for new requests to change bank details, as those could be malicious. 

Once that is done, the forwarding address in the malicious inbox rule can help you identify every email that was forwarded to the attacker. Run a message trace in the Exchange admin center for mail sent to the forwarding address to see if vendor payments were forwarded. I would recommend verifying vendor payments right away, as it's time sensitive. 

Also helpful but not as urgent: I would warn staff to look out for fake help desk calls, as they are a common way to bypass multi-factor authentication. 

Can we schedule a call for [time] to discuss next steps?

Best,
[Name]


