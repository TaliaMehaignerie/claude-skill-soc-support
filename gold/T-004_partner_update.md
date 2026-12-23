Hi Sean,

Yes, the two alerts are connected. This is a critical security incident, which we have escalated to Tactical Response, our incident response team. The first alert, Thursday's, was triggered by a malicious file that stole Alyssa's browser data and cookies. A stolen cookie was then used the following Tuesday to bypass MFA, granting the attacker access to her account. The attacker then downloaded 38 SharePoint files, triggering the second alert. 

To answer your questions: that browser data is how an attacker could get in despite Alyssa's strong password and MFA. The stolen cookie is a signed-in session that was issued after MFA was completed, so whoever holds it doesn't need the password or MFA.

The scan on Friday came back clean because the malware installed on Alyssa's computer was gone. However, the data it sent out while it was still installed can't be undone.

Here's a more detailed breakdown of what happened:

On Thursday, December 10th, at 8:41 am Mountain time, Alyssa ran `PDFPro_Setup_2026.exe`, which she downloaded from Edge. The installer started `C:\Users\alyssa.moreno\AppData\Roaming\NvContainer\nvhelper.exe --silent`, which started a hidden PowerShell that zipped Edge's Cookies file and Login Data file. It then connected to `203.0.113.120`, a Northvale Cloud Hosting server in Ashburn, Virginia. This is how the attacker got ahold of Alyssa's browser data and session token. 

On December 15, 2:12 a.m. Mountain time, a sign-in from `203.0.113.150` (Front Range Broadband, Aurora), used the same session ID as Thursday's Edge sign-in, from a different browser. During this session, 38 SharePoint files were downloaded and Outlook searches were made for "wire", "bank details", and "ACH". At 2:44 a.m., mail was accessed, and this is the last log event from the attacker. The session hasn't been revoked, so the stolen session may still work. 

The logs only show file names, so we don't know what the downloaded files contained. 

Please act on the following as soon as possible:
1. Revoke Alyssa's sessions first, then reset her password. The order is important, as the stolen cookie bypasses the password. 
2. Have her change every single password saved in the browser, as all of them may be compromised
3. Rebuild the computer, or follow Tactical Response's advice on it.
4. Since the attacker downloaded `Owner Payout Bank Details.xlsx`, warn Brightwater to confirm any change in bank details by trusted phone numbers and check any recent payments. 

We'll call within the hour to discuss next steps. 

Best,
[Name]

