# link.ps1 —— 把 store/ 下的 skill 实体挂载到各 agent 的 skills 目录
# 用法（PowerShell 7）：
#   pwsh .\link.ps1                    同步全部「已启用且已安装」的 client
#   pwsh .\link.ps1 -Client zcode      只同步指定 client
#   pwsh .\link.ps1 -DryRun            只报告将要做什么，不动磁盘
#   pwsh .\link.ps1 -Force             没检测到安装也强行建目录并挂载
#   pwsh .\link.ps1 -ListClients       列出各 client 的安装检测结果后退出
#   pwsh .\link.ps1 -OverrideGroups "workbuddy=*"   运行期临时改画像（可多次；不写盘，下次跑普通 link.ps1 自动还原）
#
# 画像写法：["core","eda"] = 只要这两组；["*"] = 全部组；["*","!file-ops","!media"] = 全部组但排除这两组。
#
# 规则：
#   - 只建 junction（目录联接），不用 symlink —— 实测非管理员即可创建
#   - 遇到真实目录（非联接）一律跳过并报 CONFLICT，绝不覆盖用户文件
#   - 摘链接用 [IO.Directory]::Delete(link,$false)；Remove-Item -Recurse 会误删源内容
#   - 没装这个 agent 就跳过，不为它凭空建目录（判据见 _common.ps1 的 Test-ClientInstalled）

param(
    [string]$Client = "",
    [string[]]$OverrideGroups = @(),
    [switch]$DryRun,
    [switch]$Force,
    [switch]$ListClients
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

. (Join-Path $PSScriptRoot "_common.ps1")

$plan = Get-ClientPlan $root
$cfg  = $plan.Config

function Get-ExpandedPath($p) { [Environment]::ExpandEnvironmentVariables($p) }

function Remove-JunctionOnly($link) {
    # 只摘链路，绝不动目标内容
    [System.IO.Directory]::Delete($link, $false)
}

# 收集 store 里的实体（local = 纯本地，fork = 有上游）
# 只有含 SKILL.md 的目录才算 skill —— 否则 skill-creator 之类工具留下的
# <name>-workspace/、evals 中间产物会被误当成 skill 挂给所有 agent
$entities = @()
$skipped = @()
foreach ($kind in @("local", "fork")) {
    $dir = Join-Path $root "store\$kind"
    if (Test-Path $dir) {
        Get-ChildItem $dir -Directory -ErrorAction SilentlyContinue | ForEach-Object {
            if (Test-Path (Join-Path $_.FullName "SKILL.md")) {
                $entities += [PSCustomObject]@{ Name = $_.Name; Target = $_.FullName; Kind = $kind }
            }
            else {
                $skipped += "$kind/$($_.Name)"
            }
        }
    }
}

# machine 档：store/machine/<主机名>/，只挂本机名匹配的那个
# 里面的内容是「只对某台机器成立」的事实（磁盘路径、机型、网络实测结果），
# 所以绝不能挂到别的机器上 —— 那会给出错误信息。
#
# 主机名匹配：%COMPUTERNAME% 统一大写返回，而目录名按命名规范是小写，
# 所以必须用大小写不敏感比较（-ieq），否则 WGC-WORK1-PX 匹不上 wgc-work1-px。
#
# host_aliases：临时等价表，把某个主机名指向另一个 machine 目录。
# 用于「主机名已改、但还没重启」的过渡期 —— 此时 %COMPUTERNAME% 还是旧名，
# 匹配不到新目录。重启后自然能匹配，届时应把该条删掉（它不会自己失效）。
$machineEntities = @()
$hostName = $env:COMPUTERNAME
$machineDir = Join-Path $root "store\machine"
$aliasNote = ""
if (Test-Path $machineDir) {
    # 解析别名（若配置了）
    $targetName = $hostName
    if ($cfg.PSObject.Properties['host_aliases']) {
        foreach ($ap in $cfg.host_aliases.PSObject.Properties) {
            if ($ap.Name.StartsWith('_')) { continue }
            if ($hostName -ieq $ap.Name) {
                $targetName = $ap.Value
                $aliasNote = "（经别名 $hostName -> $targetName）"
                break
            }
        }
    }

    Get-ChildItem $machineDir -Directory -ErrorAction SilentlyContinue | ForEach-Object {
        $dirName = $_.Name
        # 大小写不敏感比较（Windows 主机名不区分大小写）
        if ($dirName -ieq $targetName) {
            if (Test-Path (Join-Path $_.FullName "SKILL.md")) {
                $machineEntities += [PSCustomObject]@{ Name = $dirName; Target = $_.FullName; Kind = "machine" }
            }
        }
    }
}

$entities += $machineEntities

# remote skill：registry 里 mount=true 的，目录名就是它的 id（不带 local- 前缀）。
# 「这台机器有没有」只认 store/cache/<id>/ 在不在 —— 早先靠 registry 的 cached 字段判断，
# 但那记的是登记那台机器的状态，在本机会得出错误结论（该字段已移除）。
$regPath = Join-Path $root "registry.json"
$missingRemote = @()   # mount=true 但本机没有实体目录的条目（静默丢技能的常见原因）
if (Test-Path $regPath) {
    $reg = Get-Content $regPath -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($r in $reg.remote) {
        if ($r.PSObject.Properties['_example'] -and $r._example) { continue }
        if (-not $r.mount) { continue }
        $d = Join-Path $root "store\cache\$($r.id)"
        if (Test-Path $d) {
            $entities += [PSCustomObject]@{ Name = $r.id; Target = $d; Kind = "remote" }
        }
        else {
            $missingRemote += $r.id
        }
    }
}

# per-skill 例外规则：routing.json 的 skills 段可以指定某个 skill 只挂给哪些 client
# （未列出 -> 走 defaults.clients；写成空数组 -> 完全不挂）
$skillClients = @{}
if ($cfg.PSObject.Properties['skills']) {
    foreach ($sp in $cfg.skills.PSObject.Properties) {
        if ($sp.Name.StartsWith('_')) { continue }
        if ($sp.Value.PSObject.Properties['clients']) {
            $skillClients[$sp.Name] = @($sp.Value.clients)
        }
    }
}

# 功能分组：groups 段定义「技能属于哪个组」，clients.<name>.groups 是各 agent 的画像。
# 挂载决策（优先级从高到低）：
#   1) skills 段单点例外   2) 技能所在组 ∈ client 画像   3) 未归组 -> defaults.clients
#   machine 档不归组，按主机名匹配后挂给所有 client
$skillGroup   = @{}    # 技能名 -> 组名
$groupOrder   = @()    # 组名顺序（供报告）
if ($cfg.PSObject.Properties['groups']) {
    foreach ($gp in $cfg.groups.PSObject.Properties) {
        if ($gp.Name.StartsWith('_')) { continue }
        if (-not $gp.Value.PSObject.Properties['skills']) { continue }
        $groupOrder += $gp.Name
        foreach ($sk in @($gp.Value.skills)) {
            if ($sk) { $skillGroup[[string]$sk] = $gp.Name }
        }
    }
}

# 运行期覆盖（-OverrideGroups "client=组1,组2|*"）：只影响本次运行，不写 routing.json。
# 用途：临时把某个 client 挂成全部技能（如主 agent 跑探索期），下次普通 link.ps1 自动还原。
$overrideSel = @{}
foreach ($ov in @($OverrideGroups)) {
    if (-not $ov) { continue }
    if ($ov -notmatch '=') { throw "-OverrideGroups 格式应为 '<client>=<组1,组2|*|!组>'，收到: $ov" }
    $parts = $ov -split '=', 2
    $cn = $parts[0].Trim()
    if (-not $cn) { throw "-OverrideGroups 缺少 client 名: $ov" }
    $gs = @($parts[1].Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    if ($gs.Count -eq 0) { $gs = @("*") }
    $overrideSel[$cn] = $gs
}

# 各 client 的画像。未声明 groups -> 视为全部组（["*"]，避免漏挂），报告里会提示。
# 画像可写否定项："!组名" 配合 "*" 使用，表示「全部组但排除这些」。
$clientSel = @{}
foreach ($prop in $cfg.clients.PSObject.Properties) {
    if ($prop.Name.StartsWith('_')) { continue }
    if ($overrideSel.ContainsKey($prop.Name)) {
        $clientSel[$prop.Name] = @($overrideSel[$prop.Name])
    }
    elseif ($prop.Value.PSObject.Properties['groups']) {
        $clientSel[$prop.Name] = @($prop.Value.groups)
    }
    else {
        $clientSel[$prop.Name] = @("*")
    }
}

$defaultClients = @()
if ($cfg.PSObject.Properties['defaults'] -and $cfg.defaults.PSObject.Properties['clients']) {
    $defaultClients = @($cfg.defaults.clients)
}

# client 级排除：clients.<name>.exclude_skills = ["某技能", ...]
# 场景：「这个组我要，但组里个别技能对这台 agent 是噪音」。比砍整组精确，
# 也比在 skills 段给每个要排的技能列全 client 白名单好维护（一处声明，不影响别人）。
# 优先级：skills 段单点例外 > exclude_skills > 组画像 > defaults。
$clientExclude = @{}
foreach ($prop in $cfg.clients.PSObject.Properties) {
    if ($prop.Name.StartsWith('_')) { continue }
    if ($prop.Value.PSObject.Properties['exclude_skills']) {
        $clientExclude[$prop.Name] = @($prop.Value.exclude_skills | Where-Object { $_ })
    }
}

# 单个技能是否应挂给某个 client（三级优先级见上）
function Test-ShouldMount($skillName, $kind, $clientName) {
    if ($skillClients.ContainsKey($skillName)) {
        return ($clientName -in $skillClients[$skillName])
    }
    # client 级排除：即使在画像内的组、即使是 machine 档，声明排除了就不挂
    if ($clientExclude.ContainsKey($clientName) -and ($skillName -in $clientExclude[$clientName])) {
        return $false
    }
    if ($kind -eq "machine") { return $true }
    if ($skillGroup.ContainsKey($skillName)) {
        $sel = $clientSel[$clientName]
        if (-not $sel) { $sel = @("*") }
        $g = $skillGroup[$skillName]
        if ($sel -contains "*") {
            # 全部组，但排除显式否定的组："!组名"
            return -not ($sel -contains ("!" + $g))
        }
        return ($sel -contains $g)
    }
    return ($clientName -in $defaultClients)
}

$report = @()
if ($missingRemote.Count -gt 0) {
    $report += "⚠️ 登记 mount=true 但本机无实体（不会挂载，等于丢技能）: " + ($missingRemote -join ", ") + " —— 拉取后重跑本脚本"
}
$report += "entities: " + $entities.Count + " (" + (($entities | Group-Object Kind | ForEach-Object { $_.Name + ":" + $_.Count }) -join " ") + ")"
if ($groupOrder.Count -gt 0) {
    $report += "groups: " + (($groupOrder | ForEach-Object { $_ + "(" + (@($cfg.groups.PSObject.Properties[$_].Value.skills)).Count + ")" }) -join " ")
    $ungrouped = @($entities | Where-Object { $_.Kind -ne "machine" -and -not $skillGroup.ContainsKey($_.Name) -and -not $skillClients.ContainsKey($_.Name) })
    if ($ungrouped.Count -gt 0) {
        $report += "未归组（回退 defaults.clients）: " + (($ungrouped | ForEach-Object { $_.Name }) -join ", ")
    }
    $report += "client 画像: " + (($cfg.clients.PSObject.Properties | Where-Object { -not $_.Name.StartsWith('_') -and $_.Value.enabled } | ForEach-Object { $_.Name + "=[" + (@($clientSel[$_.Name]) -join ",") + "]" }) -join "  ")
}
if ($overrideSel.Count -gt 0) {
    $report += "⚠️ 运行期覆盖（未写盘，下次跑普通 link.ps1 即还原）: " + (($overrideSel.Keys | ForEach-Object { $_ + "=[" + ($overrideSel[$_] -join ",") + "]" }) -join "  ")
    $unknown = @($overrideSel.Keys | Where-Object { -not $clientSel.ContainsKey($_) })
    if ($unknown.Count -gt 0) { $report += "⚠️ 覆盖指定的 client 不存在: " + ($unknown -join ", ") }
}
if ($skillClients.Count -gt 0) {
    $report += "per-skill 例外: " + (($skillClients.Keys | ForEach-Object { $_ + " -> [" + ($skillClients[$_] -join ",") + "]" }) -join "; ")
}
if ($clientExclude.Count -gt 0) {
    $report += "client 排除: " + (($clientExclude.Keys | ForEach-Object { $_ + " 排除[" + ($clientExclude[$_] -join ",") + "]" }) -join "; ")
}
if ($skipped.Count -gt 0) {
    $report += "跳过（无 SKILL.md，不算 skill）: " + ($skipped -join ", ")
}
# 机器档：显示本机主机名和匹配结果，方便确认「哪台的档案被挂上来了」
if (Test-Path $machineDir) {
    $allMachineDirs = @(Get-ChildItem $machineDir -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.Name })
    if ($allMachineDirs.Count -gt 0) {
        $matched = @($machineEntities | ForEach-Object { $_.Name })
        $report += "machine 档: 本机 $hostName -> " +
            $(if ($matched.Count -gt 0) { "挂载 [" + ($matched -join ", ") + "]" + $aliasNote } else { "无匹配（现有: " + ($allMachineDirs -join ", ") + "）" })
        if ($aliasNote) {
            $report += "         ℹ️ 映射来自 host_aliases 别名表 —— 长期需要的勿删，仅过渡用的重启后删"
        }
    }
}

# -ListClients：只报安装检测结果，供人工核对
if ($ListClients) {
    $report += ""
    $report += "客户端安装检测："
    foreach ($c in $plan.Clients) {
        $flag = if ($c.Installed) { "已装  " } else { "未检测到" }
        $en   = if ($c.Enabled) { "enabled" } else { "disabled" }
        $report += ("  {0,-10} {1,-8} {2,-9} {3}" -f $c.Name, $flag, $en, $c.InstallReason)
    }
    return ($report -join "`n")
}

foreach ($prop in $cfg.clients.PSObject.Properties) {
    $name = $prop.Name
    $def  = $prop.Value

    if ($Client -and ($name -ne $Client)) { continue }

    if (-not $def.enabled) {
        $report += ("SKIP     {0,-10} disabled (mode={1})" -f $name, $def.mode)
        continue
    }
    if ($def.mode -ne "junction") {
        $report += ("SKIP     {0,-10} mode={1} -> 由原生配置负责，不建联接" -f $name, $def.mode)
        continue
    }

    $dir = Get-ExpandedPath $def.dir

    # 视图模式（view_dir）：junction 不建到 agent 的 skills 目录，而是建到仓库里的
    # 视图目录（_active/<client>/），再由使用方在 agent 侧建一条软链/junction 指过来。
    # 用途：agent 跑在 Windows junction 够不着的位置（如 WSL 里的 opencode）——
    # 视图是仓库本机资产，与「Windows 侧装没装这个 agent」无关，故跳过安装检测。
    $viewMode = $false
    $mountRoot = $dir
    if ($def.PSObject.Properties['view_dir'] -and $def.view_dir) {
        $viewMode = $true
        $mountRoot = Join-Path $root $def.view_dir
    }

    # 存在性判定：这台机器没装这个 agent 就不为它建目录（视图模式除外，见上）
    $info = $plan.Clients | Where-Object { $_.Name -eq $name } | Select-Object -First 1
    if (-not $viewMode -and -not $info.Installed) {
        if ($Force) {
            $report += ("FORCE    {0,-10} 未检测到安装，但 -Force 指定照挂（{1}）" -f $name, $info.InstallReason)
        }
        else {
            $report += ("NOTFOUND {0,-10} 未检测到安装，跳过（{1}）" -f $name, $info.InstallReason)
            $report += ("         想强行挂载加 -Force；想确认判据用 -ListClients")
            continue
        }
    }

    if ($viewMode) {
        if (-not (Test-Path $mountRoot)) {
            if (-not $DryRun) { New-Item -ItemType Directory -Path $mountRoot -Force | Out-Null }
            $report += ("MKDIR    {0,-10} 视图目录 {1}" -f $name, $mountRoot)
        }
        # Windows 原生版也装了（skills 的父目录在）→ 顺手把整个视图接过去，让 Windows 版与
        # WSL 版读同一份内容；没装则什么都不做。一条 junction 指整个视图，不是 per-skill。
        $agentParent = Split-Path -Parent $dir
        if (Test-Path $agentParent) {
            if (Test-Path $dir) {
                $it = Get-Item $dir -Force
                $isLink = (($it.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
                $cur = $null
                if ($isLink) { try { $cur = $it.LinkTarget } catch { $cur = $null } }
                if ($isLink -and $cur -and ($cur.TrimEnd('\') -eq $mountRoot.TrimEnd('\'))) {
                    $report += ("LINK     {0,-10} Windows 原生已接入视图（unchanged）" -f $name)
                }
                elseif ($isLink) {
                    if (-not $DryRun) {
                        Remove-JunctionOnly $dir
                        New-Item -ItemType Junction -Path $dir -Target $mountRoot | Out-Null
                    }
                    $report += ("LINK     {0,-10} Windows 原生接线指向别处，已重指视图" -f $name)
                }
                else {
                    $report += ("CONFLICT {0,-10} {1} 是真实目录，未改动 —— 清空/移走后重跑即可接入视图" -f $name, $dir)
                }
            }
            else {
                if (-not $DryRun) { New-Item -ItemType Junction -Path $dir -Target $mountRoot | Out-Null }
                $report += ("LINK     {0,-10} Windows 原生已装，{1} -> 视图" -f $name, $dir)
            }
        }
    }
    elseif (-not (Test-Path $dir)) {
        if (-not $DryRun) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
        $report += ("MKDIR    {0,-10} {1}" -f $name, $dir)
    }

    $created = 0; $ok = 0; $conflict = 0; $rebuilt = 0; $pruned = 0

    # 先清理孤儿：本系统建的 junction，但 store 里已经没有这个实体了（改名/删除后残留）
    $known = @($entities | ForEach-Object { $_.Name })
    Get-ChildItem $mountRoot -Directory -ErrorAction SilentlyContinue | ForEach-Object {
        $attrs = $_.Attributes
        if (($attrs -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) { return }
        $target = $null
        try { $target = $_.LinkTarget } catch { $target = $null }
        if (-not $target) { return }
        if (-not $target.StartsWith((Join-Path $root "store"), [StringComparison]::OrdinalIgnoreCase)) { return }
        if ($known -contains $_.Name) { return }

        if (-not $DryRun) { Remove-JunctionOnly $_.FullName }
        $pruned++
        $report += ("PRUNE    {0,-10} {1} (store 中已不存在)" -f $name, $_.Name)
    }

    foreach ($e in $entities) {
        $link = Join-Path $mountRoot $e.Name

        # 该 client 按画像/例外规则是否该挂这个技能 -> 不该挂就摘掉（已有的顺手摘）
        if (-not (Test-ShouldMount $e.Name $e.Kind $name)) {
            if (Test-Path $link) {
                $it = Get-Item $link -Force
                if (($it.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                    $t2 = $null
                    try { $t2 = $it.LinkTarget } catch { $t2 = $null }
                    if ($t2 -and $t2.StartsWith((Join-Path $root "store"), [StringComparison]::OrdinalIgnoreCase)) {
                        if (-not $DryRun) { Remove-JunctionOnly $link }
                        $pruned++
                        $report += ("UNMOUNT  {0,-10} {1}（不在该 client 画像内 / 被 exclude_skills 排除）" -f $name, $e.Name)
                    }
                }
            }
            continue
        }

        if (Test-Path $link) {
            $item = Get-Item $link -Force
            $isLink = (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)

            if (-not $isLink) {
                $conflict++
                $report += ("CONFLICT {0,-10} {1} 是真实目录，未改动" -f $name, $e.Name)
                continue
            }

            # PowerShell 7 有 LinkTarget，指向正确就跳过，避免无谓重建
            $cur = $null
            try { $cur = $item.LinkTarget } catch { $cur = $null }
            if ($cur -and ($cur.TrimEnd('\') -eq $e.Target.TrimEnd('\')) -and $item.LinkType -eq "Junction") {
                $ok++
                continue
            }

            if ($DryRun) { $rebuilt++; continue }
            Remove-JunctionOnly $link
            New-Item -ItemType Junction -Path $link -Target $e.Target | Out-Null
            $rebuilt++
        }
        else {
            if ($DryRun) { $created++; continue }
            New-Item -ItemType Junction -Path $link -Target $e.Target | Out-Null
            $created++
        }
    }

    $report += ("DONE     {0,-10} created={1} rebuilt={2} unchanged={3} pruned={4} conflict={5}" -f $name, $created, $rebuilt, $ok, $pruned, $conflict)
    if ($viewMode) {
        $report += ("         视图模式：junction 建在 {0}" -f $mountRoot)
        $report += ("         agent 侧（{0}）：Windows 原生若已装会自动接；WSL 等够不着的位置需自建一条软链指向视图" -f $dir)
    }
}

$report -join "`n"
