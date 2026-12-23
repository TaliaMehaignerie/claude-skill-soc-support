Hi Rachel,

To answer your question: you're not totally blind, as Windows and sign-in logs are still reaching the SIEM. The firewall collector is also fine; the firewall is simply sending logs to the wrong port. 

On Monday, December 14 at 3:38 p.m Pacific, an admin user, `tlarsen`, accessed the firewall settings through the web interface. At 3:41, they changed the syslog port from 514 to 5140. The login came from Larchmont's office.

Since the collector listens on UDP 514, it's no longer receiving firewall logs. Whether or not this is a security incident depends on if user `tlarsen` is someone on your team. 

To fix the firewall logs, change the syslog port on FHL-FW-01 back to 514.

I've passed the timeline to our Product Support team, who handle log ingestion. Can you investigate the `tlarsen` user and confirm they were someone from your team? If not, let us know right away, and we'll treat it as a security event.

Best,
[Name]