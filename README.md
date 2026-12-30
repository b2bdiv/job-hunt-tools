# Job Hunt Tools

Two small Python scripts for finding jobs and checking contact emails. No setup needed beyond Python 3.

- **`check_boards.py`** lists marketing and growth jobs open to India or Delhi NCR from company job boards (Greenhouse, Ashby and Lever). It shows only jobs you haven't seen. Run `python3 check_boards.py`, or add `--all` to see every match. Edit `BOARDS` to add companies.
- **`smtp_check.py`** checks if an email address exists without sending an email. Run `python3 -I smtp_check.py name@company.com`. Some mail servers accept or block every check, so treat the result as a hint.
