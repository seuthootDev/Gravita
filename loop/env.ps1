# Gravita loop settings (dot-sourced by loop.ps1)

# Model for each round. Empty string = Claude Code default.
$LoopModel        = "claude-opus-5-5"

# Max agent turns per round. Tune after reading the first logs:
# too low -> rounds get cut mid-task; too high -> runaway rounds.
$LoopMaxTurns     = 200

# Hard spend cap per round in USD (0 = no cap).
$LoopMaxBudgetUsd = 15

# Seconds to wait between rounds.
$LoopSleepSeconds = 20

# Stop after this many rounds (0 = unlimited, until loop/STOP appears).
$LoopMaxRounds    = 0

# Stop the loop after this many consecutive failed rounds (non-zero exit).
$LoopMaxConsecutiveFailures = 2

# Permission mode for headless rounds: auto | acceptEdits | bypassPermissions
# "auto" lets Claude Code's safety classifier approve routine actions.
$LoopPermissionMode = "auto"

# PATH for unattended runs (Task Scheduler does not inherit your terminal PATH).
$LoopExtraPath = @(
    "$env:APPDATA\npm",                 # claude CLI
    "C:\Program Files\Git\cmd",          # git
    "C:\Program Files\Git\bin"           # bash (used by loop/checks.sh)
)

# CPU boost while the loop runs (loop.ps1 sets PERFBOOSTMODE). 2026-12-10 (human): numba sims
# with boost on reached the ACPI critical trip (_TZ.THRM _CRT = 100 C, hard power-off) within
# seconds. On this Ryzen 7 8845HS, max processor state (PROCTHROTTLEMAX 60-99%) does NOT lower the
# clock (perf counter stayed 115-122%); only boost off does (~97%). Measured with boost off,
# t96d sum x6 back to back: 4 threads 4.4 s/run peak 73 C, 8 threads 2.7 s/run peak 77 C.
# 0 = off (loop), 2 = aggressive (this plan's normal value, restored on loop exit).
$LoopBoostMode        = 0
$LoopBoostNormal      = 2

# Temperature monitor (loop.ps1): read the CPU thermal zone every LoopTempPollSeconds while a
# round runs; log each time it reaches LoopHotC (and when it is back at LoopCoolC) and the
# per-round peak. Log only: boost is already off, and no other power setting lowers the clock.
$LoopHotC             = 85
$LoopCoolC            = 75
$LoopTempPollSeconds  = 1

# Numba threads for stage_sim (sim23/sim24), exported as NUMBA_NUM_THREADS to every round.
# 2026-12-10 (human): 8 -> 4 after two power-offs during 8-thread sim23 runs (boost on).
# 2026-12-10 21:50 (human): back to 8 now that boost is off (8 threads peaked at 77 C).
# 2026-12-11 (human): 8 -> 12 (8 threads peaked 64-79 C over a day with boost off).
$LoopNumbaThreads     = 12
