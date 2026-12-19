# Gravita autonomous dev loop.
# Each round starts a FRESH headless Claude Code session (no conversation carry-over).
# Memory lives in files: loop/PROMPT.md, docs/PROGRESS.md, docs/feedback/INBOX.md.
#
# Usage:  powershell -ExecutionPolicy Bypass -File loop\loop.ps1 [-Rounds N]
# Stop:   create loop\STOP  (the current round finishes, then the loop exits)

param([int]$Rounds = -1, [string]$TestInstruction = "")
# -TestInstruction "Reply OK": smoke-test the runner end to end (1 turn) without doing a real round.

$ErrorActionPreference = "Continue"
. "$PSScriptRoot\env.ps1"
if ($Rounds -ge 0) { $LoopMaxRounds = $Rounds }

$env:PATH = (($LoopExtraPath + ($env:PATH -split ';')) | Where-Object { $_ } | Select-Object -Unique) -join ';'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
$StopFile = Join-Path $PSScriptRoot "STOP"
$LogRoot  = Join-Path $Root "logs"
New-Item -ItemType Directory -Force $LogRoot | Out-Null
$Summary  = Join-Path $LogRoot "loop.log"

function Write-LoopLog([string]$msg) {
    $line = "[{0:yyyy-MM-dd HH:mm:ss}] {1}" -f (Get-Date), $msg
    Write-Host $line
    # Retry: a reader (e.g. a log watcher) can briefly lock the file on Windows.
    # A failed write must never kill the loop.
    for ($try = 0; $try -lt 10; $try++) {
        try { Add-Content -Path $Summary -Value $line -Encoding UTF8 -ErrorAction Stop; return }
        catch { Start-Sleep -Milliseconds 500 }
    }
}

$Instruction = "Read loop/PROMPT.md in full and follow it exactly. " +
               "You are a fresh session with no memory of previous rounds; the files are your only context. " +
               "Do exactly one task, then print the report in the format from section 4 and stop."

if ($TestInstruction) { $Instruction = $TestInstruction; $LoopMaxTurns = 1; $LoopSleepSeconds = 1 }

# Keep Windows awake while the loop runs (2026-12-05: Modern Standby after display-off idle
# froze a round for ~8h). This PC uses S0 low-power idle, where display-off idle enters standby,
# so DISPLAY_REQUIRED is needed too, not only SYSTEM_REQUIRED. Reset in the finally below.
Add-Type -Namespace Gravita -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$ES_CONTINUOUS = [uint32]2147483648; $ES_SYSTEM_REQUIRED = [uint32]1; $ES_DISPLAY_REQUIRED = [uint32]2
$null = [Gravita.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED -bor $ES_DISPLAY_REQUIRED)

# Turn CPU boost off while the loop runs. 2026-12-06..10: the laptop hard-powered-off (ACPI
# critical trip at 100 C) within seconds of heavy stage_sim searches. The old approach (max
# processor state 99%, 60% when hot) did not lower the clock on this AMD CPU; boost off does
# (see env.ps1). Restored in the finally below; after a crash it stays off until the next loop exit.
function Set-Boost([int]$mode) {
    powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PERFBOOSTMODE $mode | Out-Null
    powercfg /setdcvalueindex SCHEME_CURRENT SUB_PROCESSOR PERFBOOSTMODE $mode | Out-Null
    powercfg /setactive SCHEME_CURRENT | Out-Null
}
# Undo the old cap if an earlier version of this script left it below 100.
powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX 100 | Out-Null
powercfg /setdcvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX 100 | Out-Null
Set-Boost $LoopBoostMode

# Numba thread cap (2026-12-10, human): inherited by claude -> bash -> python in every round.
$env:NUMBA_NUM_THREADS = "$LoopNumbaThreads"

# Quiet game window (2026-12-19 INBOX, human works on the same PC): while this loop runs,
# loop/LOOP_ACTIVE holds this process id. GameState._quiet_window() (debug/editor runs only)
# mutes audio, takes no focus and moves the window off-screen while that pid is alive.
# Removed in the finally below; a stale file after a crash is ignored (pid dead).
$ActiveFile = Join-Path $PSScriptRoot "LOOP_ACTIVE"
Set-Content -Path $ActiveFile -Value "$PID" -Encoding ASCII -NoNewline

# Temperature monitor (2026-12-10, human request after repeated thermal power-offs).
# While a round runs, read the CPU thermal zone every $LoopTempPollSeconds and log when it
# reaches $LoopHotC, when it is back at $LoopCoolC, and the per-round peak. Log only.
function Get-CpuTempC {
    try {
        $s = (Get-Counter '\Thermal Zone Information(*)\Temperature' -ErrorAction Stop).CounterSamples |
             Where-Object { $_.InstanceName -match 'thrm' } | Select-Object -First 1
        if (-not $s) { $s = (Get-Counter '\Thermal Zone Information(*)\Temperature').CounterSamples | Sort-Object CookedValue -Descending | Select-Object -First 1 }
        if ($s -and $s.CookedValue -gt 200) { return [math]::Round($s.CookedValue - 273.15) }
    } catch { }
    return $null
}

# Console-event log (2026-12-16, human request: the loop vanished mid-round at 19:22 with no
# end line). Closing the window, Ctrl+C, logoff or shutdown sends a console control event to
# every process in this console; log which one arrived, straight from C# (no PowerShell
# runspace needed), then let Windows end the process as usual. No such line + no "loop exit"
# = the process was killed from outside (task manager, taskkill, out of memory).
Add-Type -TypeDefinition @'
using System; using System.IO; using System.Runtime.InteropServices;
namespace Gravita {
public static class CtrlLog {
    delegate bool Handler(uint ctrlType);
    [DllImport("kernel32.dll")] static extern bool SetConsoleCtrlHandler(Handler h, bool add);
    static Handler keep; static string path;
    public static void Install(string logPath) {
        path = logPath; keep = new Handler(On); SetConsoleCtrlHandler(keep, true);
    }
    static bool On(uint t) {
        string[] names = { "CTRL_C", "CTRL_BREAK", "CLOSE (window closed)", "", "", "LOGOFF", "SHUTDOWN" };
        string n = t < names.Length && names[t] != "" ? names[t] : ("type " + t);
        try {
            File.AppendAllText(path, string.Format("[{0:yyyy-MM-dd HH:mm:ss}] console event {1} -> loop process {2} is being ended\r\n",
                DateTime.Now, n, System.Diagnostics.Process.GetCurrentProcess().Id), new System.Text.UTF8Encoding(false));
        } catch { }
        return false;   // keep the default behaviour (the process ends)
    }
}}
'@
[Gravita.CtrlLog]::Install($Summary)

$round = 0
$fails = 0
Write-LoopLog "loop start (maxRounds=$LoopMaxRounds, maxTurns=$LoopMaxTurns, model=$LoopModel, keep-awake on, cpu boost mode $LoopBoostMode, temp log ${LoopHotC}C/${LoopCoolC}C every ${LoopTempPollSeconds}s, numba threads $LoopNumbaThreads)"

try {
while ($true) {
    if (Test-Path $StopFile) {
        $reason = (Get-Content $StopFile -Raw -ErrorAction SilentlyContinue)
        Write-LoopLog "STOP file present -> exit. $reason"
        break
    }
    if ($LoopMaxRounds -gt 0 -and $round -ge $LoopMaxRounds) {
        Write-LoopLog "reached maxRounds=$LoopMaxRounds -> exit"
        break
    }

    $round++
    $now = Get-Date
    $dayDir = Join-Path $LogRoot ("{0:yyyy-MM-dd}" -f $now)
    New-Item -ItemType Directory -Force $dayDir | Out-Null
    $log = Join-Path $dayDir ("{0:HHmmss}-round{1}.jsonl" -f $now, $round)
    $head = (git rev-parse --short HEAD) 2>$null
    Write-LoopLog "round $round start (HEAD=$head) -> $log"

    $cliArgs = @("-p", "`"$Instruction`"",
                 "--output-format", "stream-json", "--verbose",
                 "--max-turns", "$LoopMaxTurns",
                 "--permission-mode", $LoopPermissionMode)
    if ($LoopModel)            { $cliArgs += @("--model", $LoopModel) }
    if ($LoopMaxBudgetUsd -gt 0) { $cliArgs += @("--max-budget-usd", "$LoopMaxBudgetUsd") }

    # Run via Start-Process with file redirection (not a PowerShell pipeline):
    # - a pipeline waits for every grandchild that inherited stdout;
    # - stderr goes to its own file instead of becoming PowerShell error records.
    $errLog = [System.IO.Path]::ChangeExtension($log, ".stderr.txt")
    $claudeCmd = (Get-Command claude.cmd -ErrorAction Stop).Source  # not "claude": that is the bash shim (not a Win32 app)
    $proc = Start-Process -FilePath $claudeCmd -ArgumentList $cliArgs -NoNewWindow -PassThru `
                          -RedirectStandardOutput $log -RedirectStandardError $errLog
    $null = $proc.Handle   # PS5.1: cache handle or ExitCode comes back empty
    $hot = $false; $peak = 0; $hotCount = 0
    while (-not $proc.WaitForExit($LoopTempPollSeconds * 1000)) {
        $t = Get-CpuTempC
        if ($null -eq $t) { continue }
        if ($t -gt $peak) { $peak = $t }
        if (-not $hot -and $t -ge $LoopHotC) {
            $hot = $true; $hotCount++
            Write-LoopLog "temp $t C >= $LoopHotC (hot)"
        } elseif ($hot -and $t -le $LoopCoolC) {
            $hot = $false
            Write-LoopLog "temp $t C <= $LoopCoolC (cooled)"
        }
    }
    if ($peak -gt 0) { Write-LoopLog "round $round temp peak=${peak}C hot=$hotCount" }
    $code = $proc.ExitCode

    # Pull the final report text out of the stream for the summary log.
    $result = ""
    try {
        $last = Get-Content $log -Encoding UTF8 | Where-Object { $_ -match '"type":"result"' } | Select-Object -Last 1
        if ($last) {
            $obj = $last | ConvertFrom-Json
            $result = ($obj.result -replace "`r?`n", " | ")
            Write-LoopLog ("round $round cost=`${0:N2} turns={1} subtype={2}" -f $obj.total_cost_usd, $obj.num_turns, $obj.subtype)
        }
    } catch { }
    if (-not $result) {
        # No result line: the round's claude ended mid-work (2026-12-16 19:22). Log what we know.
        $ran = (Get-Date) - $now
        $lastLine = ""; $errTail = ""
        try {
            $l = Get-Content $log -Encoding UTF8 -Tail 1
            if ($l) {
                $o = $l | ConvertFrom-Json
                $when = $o.timestamp; if (-not $when) { $when = $o.written_at }
                $lastLine = "type=$($o.type)$(if ($o.subtype) { '/' + $o.subtype }) at=$when"
            }
        } catch { $lastLine = "(unreadable)" }
        try { $errTail = ((Get-Content $errLog -Raw -ErrorAction Stop) -replace "`r?`n", " | ").Trim() } catch { }
        if ($errTail.Length -gt 300) { $errTail = $errTail.Substring($errTail.Length - 300) }
        if (-not $errTail) { $errTail = "(empty)" }
        $ranStr = $ran.ToString("hh\:mm\:ss")
        Write-LoopLog "round $round ended WITHOUT a result (exit=$code, ran $ranStr) last transcript entry: $lastLine; stderr: $errTail"
    }
    $newHead = (git rev-parse --short HEAD) 2>$null
    Write-LoopLog "round $round end (exit=$code, HEAD=$newHead) $result"

    if ($code -ne 0) { $fails++ } else { $fails = 0 }
    if ($fails -ge $LoopMaxConsecutiveFailures) {
        Set-Content -Path $StopFile -Value "auto-stop: $fails consecutive failed rounds (see logs)" -Encoding UTF8
        Write-LoopLog "too many consecutive failures -> wrote STOP"
        break
    }

    if (-not (Test-Path $StopFile)) { Start-Sleep -Seconds $LoopSleepSeconds }
}
} finally {
    Write-LoopLog "loop cleanup (finally) after round $round"
    $null = [Gravita.Power]::SetThreadExecutionState($ES_CONTINUOUS)   # allow sleep again
    Set-Boost $LoopBoostNormal
    Remove-Item -Path $ActiveFile -Force -ErrorAction SilentlyContinue
}
Write-LoopLog "loop exit"
