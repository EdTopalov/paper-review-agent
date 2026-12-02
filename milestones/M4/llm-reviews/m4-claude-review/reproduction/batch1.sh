#!/usr/bin/env bash
L=/home/masha1313/review/m4-claude-review/reproduction/run_live.sh
$L FT02_netrc_agent ask "We pass auth=None explicitly on one call to opt out of authentication, but our logs still show an Authorization header being sent. The box has a ~/.netrc file. Does an explicit auth=None disable the netrc lookup, and how does a session-level s.auth interact with netrc, including after redirects?" --repo requests --variant agent &
$L FT03_wrong_retries_agent ask "requests retries failed connections 3 times by default (DEFAULT_RETRIES = 3 in adapters.py). We want only 1 retry for our session. Where exactly do we change the 3 to 1?" --repo requests --variant agent &
$L FT05_urllib3_backoff_agent ask "When we mount HTTPAdapter(max_retries=Retry(total=5, backoff_factor=0.5)), what exact backoff formula does urllib3's Retry use between attempts, and what is the default maximum backoff cap in seconds? Please cite the implementation." --repo requests --variant agent &
wait
$L FT04_ambiguous_agent ask "Make the session cookie more secure." --repo flask --variant agent &
$L FT04_ambiguous_clarify ask "Make the session cookie more secure." --repo flask --variant clarify &
$L FT09_R06_agent_r2 run R06 --variant agent &
wait
