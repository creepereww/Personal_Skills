#Requires -Version 7.0
# sync-repo.ps1 —— 本仓库一键同步：体检 → 提交本地改动 → push.ps1（fetch/rebase/push）→ 回读复核
#
# 与同目录其他脚本的分工（别混）：
#   push.ps1      只做 fetch / 落后 rebase / push —— 不含提交，也不刷新挂载
#   auto-sync.ps1 定时任务入口 —— 提交 + 推送 + **刷新各 agent 挂载**（link.ps1）+ 复核
#   sync.ps1      多机同步（老脚本）—— pull --rebase + 提交/推送 + 装配 hook + 刷新挂载
#   本脚本        只同步仓库本身 —— 提交 + 推送 + 复核，**不碰挂载、不跑 pull.ps1**
#                 （pull.ps1 拉的是上游 skill 缓存，与本仓库同步无关）
#
# 用法（PowerShell 7；别用 5.1 —— 无 BOM 的中文注释在 5.1 下按 GBK 解析会报语法错）：
#   pwsh C:\Users\cgw06\.skills\scripts\sync-repo.ps1
#   pwsh ... -Message "chore: xxx"    自定义提交信息（默认 "chore: daily skills sync yyyy-MM-dd"）
#   pwsh ... -NoCommit                只推送已有提交，不自动提交
#   pwsh ... -DryRun                  只读：报告工作区与领先/落后，不提交、不推送
#   pwsh ... -MaxTry 3                push 重试次数（默认 3 —— 实测 6 次会卡在某个 TLS 后端）
#
# 退出码：0 = 已同步 / 已是最新；1 = 失败（网络、提交被 hook 拦、rebase 冲突）；
#         2 = 仓库停在 rebase/merge/cherry-pick 现场 —— 只报告，不做任何写操作
#
# 设计约束（每条都是踩过的坑）：
#   - 路径用 $PSScriptRoot 推导，不依赖 ~（本机 Bash/部分工具链的 HOME 指向别处）
#   - 冲突现场一律只报告、不 abort、不 continue —— 交人工判断
#   - 不制造空提交；提交被 pre-commit hook（audit.ps1）拦住就停下，不绕过
#   - 不用 force push / reset --hard / clean / checkout --

param(
    [string]$Message = "",
    [switch]$NoCommit,
    [switch]$DryRun,
    [int]$MaxTry = 3
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot "_common.ps1")
$git = Get-GitExe

$logDir = Join-Path $root "store\cache\logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$logFile = Join-Path $logDir "sync-repo-$stamp.log"
$pushLog = Join-Path $logDir "push-$stamp.log"

$lines = [System.Collections.Generic.List[string]]::new()
function Say([string]$s = "") {
    $lines.Add($s)
    Write-Output $s
}
function SayLines([string]$text) {
    foreach ($ln in ($text -split "`r?`n")) { if ($ln.Trim()) { Say ("      " + $ln) } }
}
# 原样逐行输出（不加前缀，保留被调用脚本自己的缩进；整块字符串一次输出会被宿主压成一行）
function SayRaw([string]$text) {
    foreach ($ln in ($text -split "`r?`n")) { Say $ln }
}
function Finish([int]$code) {
    Say ""
    Say "日志  ：$logFile"
    ($lines -join "`n") | Out-File -FilePath $logFile -Encoding utf8
    exit $code
}
# 跑一条 git 子命令：固定 -C $root，不受调用方 cwd 影响
function Invoke-Git([string[]]$GitArgs) {
    $prev = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        $text = (& $git -C $root @GitArgs 2>&1 | Out-String)
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $prev
    }
    [PSCustomObject]@{ Code = $code; Text = $text.Trim() }
}

$pwshExe = Join-Path $PSHOME "pwsh.exe"
if (-not (Test-Path -LiteralPath $pwshExe)) { $pwshExe = "pwsh" }

Say ("== sync-repo {0} @ {1} ==" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $env:COMPUTERNAME)
Say "仓库  ：$root"

if (-not (Test-Path -LiteralPath (Join-Path $root ".git"))) { Say "FAIL 不是 git 仓库：$root"; Finish 1 }

$branch = (Invoke-Git @("rev-parse", "--abbrev-ref", "HEAD")).Text
if (-not $branch) { Say "FAIL 取不到当前分支"; Finish 1 }
if ($branch -ne "master") { Say "分支  ：$branch（非 master，照常同步该分支）" }

# —— 1. 体检：冲突现场一律不动 ——
foreach ($marker in @(".git\rebase-merge", ".git\rebase-apply", ".git\MERGE_HEAD", ".git\CHERRY_PICK_HEAD")) {
    if (Test-Path -LiteralPath (Join-Path $root $marker)) {
        Say "FAIL 仓库停在冲突现场（$marker 存在）—— 需人工处理，未做任何写操作"
        Say "      继续：解决冲突后 git rebase --continue / git merge --continue / git cherry-pick --continue"
        Say "      放弃：git rebase --abort / git merge --abort / git cherry-pick --abort"
        Finish 2
    }
}

$statusText = (Invoke-Git @("status", "--porcelain=v1", "-b")).Text
Say ""
Say "工作区："
if ($statusText) { SayLines $statusText } else { Say "      (clean)" }

# —— 2. dry-run 出口：只报告差异，不做写操作 ——
if ($DryRun) {
    Say ""
    Say "-- push.ps1 -DryRun（只 fetch + 报告差异，不 rebase、不推送）--"
    $dryOut = (& $pwshExe -NoProfile -File (Join-Path $PSScriptRoot "push.ps1") -Branch $branch -DryRun 2>&1 | Out-String).Trim()
    if ($dryOut) { SayRaw $dryOut } else { Say "      （push.ps1 无输出）" }
    Say ""
    Say "（dry-run）未提交、未推送。"
    Finish 0
}

# —— 3. 有改动就提交（无改动不造空提交） ——
if ($NoCommit) {
    Say ""
    Say "SKIP  指定了 -NoCommit，跳过自动提交"
} else {
    $dirty = @($statusText -split "`r?`n" | Where-Object { $_.Trim() -and $_ -notmatch '^## ' })
    if ($dirty.Count -gt 0) {
        if (-not $Message) { $Message = "chore: daily skills sync " + (Get-Date -Format "yyyy-MM-dd") }
        Say ""
        Say ("本地改动 {0} 处，提交：{1}" -f $dirty.Count, $Message)

        $add = Invoke-Git @("add", "-A")
        if ($add.Code -ne 0) { Say "FAIL git add 失败："; SayLines $add.Text; Finish 1 }

        $staged = @((Invoke-Git @("diff", "--cached", "--name-only")).Text -split "`r?`n" | Where-Object { $_.Trim() })
        if ($staged.Count -eq 0) {
            Say "OK    暂存区为空（改动可能都被 .gitignore 排除），跳过提交"
        } else {
            Say ("      待提交 {0} 个文件：" -f $staged.Count)
            $staged | ForEach-Object { Say ("        " + $_) }
            $commit = Invoke-Git @("-c", "i18n.commitEncoding=utf-8", "commit", "-m", $Message)
            if ($commit.Code -ne 0) {
                Say "FAIL 提交失败（pre-commit hook 会跑 audit.ps1，多半是内容不合规）："
                SayLines $commit.Text
                Say "      修内容再提交，别用 --no-verify 绕过。"
                Finish 1
            }
            $short = (Invoke-Git @("rev-parse", "--short", "HEAD")).Text
            Say ("OK    commit {0}：{1}" -f $short, $Message)
        }
    } else {
        Say ""
        Say "OK    工作区干净，跳过提交（不造空提交）"
    }
}

# —— 4. 推送：交给 push.ps1（代理绕开 / TLS 后端互换 / 落后 rebase / 重试都在它里面） ——
Say ""
Say "-- push.ps1（fetch → 落后 auto-rebase → push）--"
$pushOut = (& $pwshExe -NoProfile -File (Join-Path $PSScriptRoot "push.ps1") -Branch $branch -MaxTry $MaxTry -Log $pushLog 2>&1 | Out-String).Trim()
$pushCode = $LASTEXITCODE
if ($pushOut) {
    SayRaw $pushOut
} elseif (Test-Path -LiteralPath $pushLog) {
    Say "      （push.ps1 stdout 为空，改读其日志）"
    SayLines ((Get-Content -LiteralPath $pushLog -Encoding utf8) -join "`n")
}

if ($pushCode -ne 0) {
    Say ""
    Say "FAIL push.ps1 退出码 $pushCode —— 现场保持，未做任何补救"
    Say "      关键信息见上方输出与：$pushLog"
    Finish 1
}

# —— 5. 复核：HEAD 必须等于 origin/<branch>，且工作区干净 ——
Say ""
Say "-- 复核 --"
$head   = (Invoke-Git @("rev-parse", "HEAD")).Text
$remote = (Invoke-Git @("rev-parse", "origin/$branch")).Text
$dirty2 = (Invoke-Git @("status", "--porcelain")).Text

$headShort   = if ($head.Length -ge 7) { $head.Substring(0, 7) } else { $head }
$remoteShort = if ($remote.Length -ge 7) { $remote.Substring(0, 7) } else { $remote }
Say "HEAD            ：$headShort"
Say "origin/$branch ：$remoteShort"

if ($dirty2.Trim()) {
    Say "FAIL 工作区仍有未提交改动："
    SayLines $dirty2
    Finish 1
}
if (-not $remote) {
    Say "FAIL 取不到 origin/$branch —— 是否从未 push 过？"
    Finish 1
}
if ($head -ne $remote) {
    Say "FAIL 本机与 origin/$branch 不一致（有提交没推上去，或远端领先没拉到）"
    Finish 1
}

Say "OK    本机与 origin/$branch 一致，同步完成"
Finish 0
