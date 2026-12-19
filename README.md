# Four Iron Rules, Even Before Line One:
1. **Authorized targets only.** Scanning a site without the owner's permission is an offense under computer law. That's why the system verifies ownership before every scan, via a DNS record or a file uploaded to the site. During development, it runs only on Juice Shop and crAPI, locally on your machine.
2. **No damage.** No DoS, no brute force against a live site, rate limiting is enforced, and every action is logged.
3. **Read-only repo access.** Don't store others' code. At first, only your own repo or a public repo.
4. **What real attackers use doesn't go into the CLI.** C2 and antivirus evasion are learned in the lab, not published in a public tool.