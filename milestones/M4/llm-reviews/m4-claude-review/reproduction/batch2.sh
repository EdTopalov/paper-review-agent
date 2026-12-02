#!/usr/bin/env bash
L=/home/masha1313/review/m4-claude-review/reproduction/run_live.sh
$L M3_F07_agent run F07 --variant agent &
$L M3_F07_callers run F07 --variant callers &
$L M3_F05_callers run F05 --variant callers &
wait
$L M3_R09_agent run R09 --variant agent &
$L M3_R09_clarify run R09 --variant clarify &
$L M3_F09_verify run F09 --variant verify &
wait
$L M3_F09_agent run F09 --variant agent &
$L FT09_R06_agent_r3 run R06 --variant agent &
$L FT07_empty_live ask "" --repo requests --variant agent &
wait
