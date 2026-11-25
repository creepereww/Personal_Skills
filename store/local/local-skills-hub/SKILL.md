---
name: local-skills-hub
description: 本机全局 skill 仓库（~/.skills）的使用规则与强制约束。动手前必读 —— 涉及新增/修改/删除任何 skill、用 skill-creator 创建 skill、排查 skill 没生效、把 skill 推送到其他电脑时；「skills 更新」「同步技能库」「拉远端同步」等更新仓库的意图也归它管，附 qoder 等 agent 的 AGENTS.md 自动触发提示词。挂载按 groups 画像，组内个别技能不要时用 clients.exclude_skills 排除（给职能单一的 agent 减噪）。含授权规则：完善中（v0.x）可直接改并回报，已完善（v1.0+）必须先确认或写 proposals/。
version: v0.26
---

# Skills Hub

全机器的 skill 只有一份实体，放在 `~/.skills/store/`，通过 junction 挂给各个 agent。

## 结构

```
~/.skills/store/local/   纯本地 skill（跨机器成立）
~/.skills/store/fork/    从 GitHub 派生的 skill（含 .upstream 溯源）
~/.skills/store/cache/   远程 skill 缓存（不进 Git）
~/.skills/store/machine/ 机器专属 skill，一个主机名一个目录，只挂本机那个
~/.skills/routing.json   各 agent 挂载点 + 安装检测 + 功能分组(groups)与 agent 画像
~/.skills/registry.json  远程 skill 清单
~/.skills/proposals/     待审批提案（只有 v1.0+ 的 skill 才需要走这里）
~/.skills/scripts/_common.ps1  共用探测函数（别在各脚本里重复实现）
```

## ⚠️ 先分类：通用 / 机器专属 / agent 专属

写任何环境信息前先问两句：

| 这个事实… | 放哪 | 为什么 |
|---|---|---|
| 换台机器、换个 agent 都成立 | `store/local/` | 再按 `routing.json` 的 `groups` 归组，由各 agent 画像决定挂不挂 |
| **只对某台机器成立**（磁盘路径、机型、网络实测） | `store/machine/<主机名>/` | 脚本只挂**本机主机名匹配**的那个，不会跑到别的机器上 |
| **只对某个 agent 成立** | `store/local/` + `routing.json` 的 `groups` 分组 + 该 agent 画像 | 别的 agent 读到是噪音 |

**机器专属信息绝不放 `store/local/`** —— 那会跟着 Git 跑到别的机器上，给出错误信息。
（真踩过：`local-wgc-machine` 把家那台的「github.com:443 超时」带到了公司电脑上，
而公司电脑直连是通的，会让人白折腾 SSH 和代理。）

`store/machine/<主机名>/` 的 `SKILL.md` 里 **frontmatter 的 `name` 必须等于目录名**（小写），
且 `%COMPUTERNAME%` 是大写返回 —— 脚本用**大小写不敏感**比较匹配，写小写没问题。

## ⚠️ 脚本不写死「本机事实」

仓库跟着 Git 在多台机器上跑，各机器的 git 位置、装了哪些 agent 都不同。
**凡是不通用的都得探测，不能硬编码** —— 两处已有现成函数（`scripts/_common.ps1`），别重新发明：

| 探测对象 | 函数 | 优先级 |
|---|---|---|
| git.exe | `Get-GitExe` | `$env:SKILLS_GIT` > PATH > 常见安装位置 |
| agent 装没装 | `Test-ClientInstalled` | `routing.json` 的 `detect` > 默认看 skills 目录的父目录 |

- **没装的 agent 不挂、也不给它建目录**（旧行为是 `enabled` 就建，会在干净机器上凭空造空壳目录）。
- `detect` 约定：不写 -> 看父目录；`[]` -> 不探测、永远视为已装；路径数组 -> 存在才算；`detect_any: true` -> 任一存在即可。
- 加新 agent 时**必须想清楚它的 `detect`**：skills 目录父目录不存在的，要显式给安装路径，否则永远挂不上。agent 跑在 Windows 之外（如 WSL 里的 opencode）就用**视图模式**，见下节。
- 调试用 `link.ps1 -ListClients`（列每个 client 的判定依据）；判错了用 `-Force` 强行挂或改 `detect`。

### 接新 agent 的四步核对（别省，省了必返工）

按这个顺序，别上来就改 `routing.json`：

1. **grep 我们的文档有没有它** —— 多半是"压根没记"，那问题就不是"记录错了"而是缺项
2. **本机 `ls` 实测** —— 但注意：**目录不存在 ≠ 不一致**。很多 agent（Qoder 就是）默认不预建 `skills/`，
   官方明说要自己 `mkdir`，所以"没有"是**正常状态**，别据此判定有问题
3. **查官方 docs，拿一手出处** —— 开源/CLI 类必有文档站（`docs.xxx.com`），查不到就换个产品线名再查
4. **三方整理只当线索** —— 社区整理的优先级、路径经常写反（Qoder 的"同名谁覆盖谁"就被写反过），
   必须回到官方确认；官方没给的（如 `~/.qoder/agents/`）标 ⚠️ 并注明"官方未给路径"

**两条产品线要分开注册**：同一个 agent 有国际版/CN 版之分时（Qoder: `~/.qoder` vs `~/.qoder-cn`），
配置根目录不同，**各注册一条 client**，让没装的那条被 `detect` 自动跳过 —— 只写一条的话，
换台装另一个版本的机器就会漏挂。

### 视图模式：agent 跑在 junction 够不着的地方（如 WSL 里的 opencode）

client 定义里写 `view_dir` 即进入**视图模式**：junction 不建到 agent 的 skills 目录，而是建到
仓库里的 `_active/<client>/`，agent 侧由使用方接过去；该 client **自动跳过安装检测**
（视图是本机资产，与 Windows 侧装没装这个 agent 无关）。目前 **opencode** 与 **trae-plugin** 用。

**三种「agent 侧接过去」的姿势**：

| 场景 | 接法 |
|---|---|
| skills 目录**固定，且是原生配置**（WSL 里的 opencode v2） | 配置里直指 `_active/<client>`，零文件系统操作（见下面 v2 自举） |
| skills 目录**固定，只能靠软链**（opencode v1；**Trae VS Code 插件（Remote-WSL）→ WSL 侧 `~/.marscode/skills`**） | 在 agent 那一侧 `ln -s /mnt/c/.../_active/<client> <目标>`；**目标名必须先腾空** |
| 路径**随项目变**（Trae 的项目级 `.trae/skills/`） | `link-trae-project.ps1 -Project <项目路径>`，每个项目跑一次；`-Remove` 摘掉 |

> **⚠️ 通用硬规则：软链前目标名必须不存在。**
> `ln -s 目标 链接名` 遇到**已存在的真实目录**时不会替换，而是把链接建到**目录内部**
> （变成 `链接名/<basename>`）—— 命令不报错、`ln` 显示"成功"，但完全不生效。
> 曾在 `~/.marscode/skills`（Trae WSL 插件）上踩过：链接被塞成 `skills/trae`，
> Trae 一个技能都没读到。正确顺序：`mv 旧目录 旧目录.bak-<日期>` → 再 `ln -s`。
> Windows 侧 `mklink /J`、`New-Item -ItemType Junction` 同理。

- 视图模式下 `link.ps1` 仍会顺手把 agent 的**固定** skills 目录接过去（`~/.trae/skills` 就是这么接上的，
  但它只对 **Windows 侧 Trae IDE** 有效；WSL 侧插件读 `~/.marscode/skills`，得在 WSL 里另建软链）；
  项目级没有固定路径，只能逐个项目跑脚本。
- WSL 侧接了软链之后，**新增技能只需跑 `link.ps1`**（Windows 侧）—— 软链指向视图，视图内的 junction
  由脚本更新，WSL 那侧不用再动。
- `trae-plugin` 与 `opencode` 是**同一套画像 + 同一份 exclude_skills** —— 这是「两边内容同步」的实现方式：
  实体都在 `store/`，两个视图各建 junction 指过去。**改画像必须两边一起改**，否则立刻不同步。

视图的第二个作用是**按画像过滤**（只挂画像所含组），所以即便 opencode 新版能扫深层目录，也别直链
`store/` —— 会把生活类组一起灌进去。

opencode 的层级规则**分版本，照着改之前先确认版本**：

| 版本 | 规则 | 挂法 |
|---|---|---|
| v1 | 只认 `skills/<name>/SKILL.md` **一层** | 必须视图 + 软链 |
| v2（2.x） | 支持嵌套**最深六层**；`opencode.json(c)` 有 `skills` 数组可写绝对路径 | **首选直接配路径，零文件系统操作** |

**v2 自举（当前推荐）**：编辑 `~/.config/opencode/opencode.jsonc`，视图仍由 `link.ps1` 维护：

```jsonc
{ "skills": ["/mnt/c/Users/<你>/.skills/_active/opencode"] }
```

（路径按 **WSL 视角**写 `/mnt/c/...`；和软链方案**别同时用**，否则同一批 skill 会被两个来源重复注册）

**v1 自举（或想用默认位置）**：

```bash
pwsh scripts/link.ps1                                          # 先建视图
cd /mnt/c/Users/<你>/.skills && ln -s "$PWD/_active/opencode" ~/.config/opencode/skills
```

- 软链方案同样受上面那条硬规则约束：`~/.config/opencode/skills` 必须**不存在**
- 建完**新开** opencode 会话才生效（skill 列表是会话启动时快照的）
- **Windows 原生也装了 opencode**：视图模式下 `link.ps1` 检测到 `~/.config/opencode` 在，会自动把
  `~/.config/opencode/skills` 接成指向视图的 junction —— 原生版与 WSL 版读同一份
- `wsl2win`（`Personal_Dotfiles` 仓库）是 v1/软链路线的便利工具，v2 配路径的话用不上

### 跨系统 agent（WSL 里的 opencode 等）改仓库 skill

跑在 WSL 的 agent 通过 `/mnt/c/...` + 视图进到仓库，**能改，但姿势要对**：

| 操作 | 视图里能不能做 | 正确做法 |
|---|---|---|
| 改已有 skill 的内容 | ✅ 穿透写入实体 | 直接编辑 `_active/<client>/<名>/SKILL.md` 或 `references/*` |
| 给已有 skill 加文件 | ✅ 同上 | 同上 |
| **新建 / 删除整个 skill 目录** | ⚠️ **别在视图里做** | 在 `store/local/` 下增删，再跑 `link.ps1` 刷视图 |

- 视图里全是 Windows junction，drvfs 会跟随重解析点 —— 所以改内容**落到 `store/` 实体**，不是改副本（视图里没有副本）。
- 但在 junction 上 `rm -rf` / `mkdir` 的行为取决于 drvfs 如何处理重解析点（删链接 / 删目标 / 直接失败三者皆有可能），
  所以增删技能一律回到 `store/local/`。
- **新增技能后视图不会自动多出 junction** —— 必须在 Windows 侧跑一次 `link.ps1`，否则 agent 读不到新技能。
- 写入用 LF：`.gitattributes` 对 `*.md`、`*.sh`、`win/` 下的配置都锁了 LF。drvfs 下写的文件权限可能变 777，
  Windows 侧 git 不记录 unix 权限位，不影响。
- 改完**新开会话**才生效（skill 清单是会话启动时快照的）。

## 🚫 修改 skill 的授权规则

skill 分两个成熟度，**权限不同**：

| 阶段 | version | 谁能改 |
|---|---|---|
| **完善中** | `v0.x` | 模型**直接改**，不必事先确认 —— 改完回报"改了哪个文件、改了什么"即可 |
| **已完善** | `v1.0+` | 改动**必须先经用户确认**：说清改哪个文件、删什么、加什么 |

**晋级由用户点头，不看版本号走没走满。** `v0.x` 可以一直是 `0.10`、`0.11` 地往上加；
简单的 skill 也可能 `0.2` 之后直接跳 `1.0`。模型只能**建议**"它稳定了，要不要转 v1.0"，**不能自己升**。

**小改例外**（两种阶段都可直接做）：错别字、补一行说明、修失效的路径。

**大改必须确认**（针对已完善的 skill）：删章节、重写、拆分、改挂载范围/受众、动脚本或路由配置。

### 任务中发现某个 skill 不好用，怎么办

| skill 成熟度 | 做法 |
|---|---|
| `v0.x` | **直接改** —— 包括 `store/` 下的实体文件、skill 自带的脚本。改完回报改了哪里。 |
| `v1.0+` | **不得直接改**，写 `~/.skills/proposals/<skill>.md` 等人批准 |

```markdown
# proposal: <skill 名>
## 症状
（哪一步失败或产出不对）
## 建议改动
（要增补/修改什么）
## 待插入位置
（在哪个章节）
```

判断标准只有一条：**用户是否知道并同意这次改动**。
`v0.x` 的情况下，"知道"可以发生在**改动之后**（回报即知情）；`v1.0+` 必须发生在**之前**。

**为什么 v0.x 不走提案**：提案的意义是给用户一道审批手续，而完善中的 skill 本来就处于"边写边试"，
每次确认会拖死迭代 —— 顺手修掉、事后说清，比攒一份提案更省事也更准。

**为什么 v1.0+ 必须走**：已发布的 skill 是资产，一次误删就没了
（尤其删掉的可能是"看起来没用但实际关键"的内容）。

### ⚠️ 两类规则别混为一谈

**成熟度决定的是「流程」**（改之前要不要问用户），**不决定「内容」**。内容规范与成熟度无关，
`v0.x` 的 skill 一样要守：

- 不写日期、不写 changelog、不写改动原因、不写第一人称复盘
- 命名合规、`version: vX.Y` 格式正确、description 长度合规
- **只放稳定的方法，不放会过期的数据**（体积、条数、版本号这类 → 放到项目自己的文档里）

**教训**：曾有个 agent 单独加载某个 `v0.x` skill 做任务，往里塞了一整节"当前实况"（含日期和一堆会变的计数）——
它是好意（那些数字确实有用），但 ① 它没读到本 skill（skill 间无依赖，见下），② "完善中"被理解成了"随便写"。
结果：skill 里混进了会过期的内容，审计才抓出来。

### ⚠️ 每个 skill 都要能"自解释"

因为 skill 之间没有依赖机制（见下），**不能指望改某个 skill 时模型会去读本 skill**。
所以每个**会被单独加载**的 skill，都该在开头用几行写清"改我时要守什么"（尤其禁止项和易错点）——
包括**自己的成熟度**（`v0.x` 可直接改 / `v1.0+` 先确认），免得改的人还要跑回来查这张表。
派生版 skill-creator 就是这么做的（开头内嵌了本机适配说明）。

### 版本号怎么配合成熟度

- **完善中（`v0.x`）**：无论局部补充还是结构重写，**都只动小数位**（`0.9` → `0.10` → `0.11`）。
  整数位保持 0，**直到用户点头**
- **已完善（`v1.0+`）**：局部补充 Y+1；结构重写 X+1（如 `v1.4` → `v2.0`）
- 一律**不写 changelog、不写日期、不写改动原因** —— skill 正文要占上下文，能省则省

## 常用操作

```powershell
pwsh ~/.skills/scripts/link.ps1                 # 刷新挂载（新增/改名后必做）
pwsh ~/.skills/scripts/link.ps1 -DryRun         # 先看会做什么
pwsh ~/.skills/scripts/link.ps1 -ListClients    # 看各 agent 装没装、判定依据
pwsh ~/.skills/scripts/sync.ps1                 # 拉取 + 刷新
pwsh ~/.skills/scripts/sync.ps1 -Commit "msg"   # 提交 + 同步
pwsh ~/.skills/scripts/auto-sync.ps1            # 无人值守一把过（定时任务入口，见下节）
pwsh ~/.skills/scripts/dotfiles-sync.ps1        # 同一套流程用于 Personal_Dotfiles（默认 ~/.dotfiles）
pwsh ~/.skills/scripts/sync-preferences.ps1     # 分发偏好（sync.ps1 不含这步）
pwsh ~/.skills/scripts/audit.ps1                # 合规检查（提交时 hook 自动跑，也可手动）
pwsh ~/.skills/scripts/install-hook.ps1         # 装配 pre-commit hook（新机器 clone 后必做）
pwsh ~/.skills/scripts/install-hook.ps1 -Check  # 只校验在不在位，不改盘
```

## 无人值守同步（定时任务入口）

`scripts/auto-sync.ps1` 把一次同步做成可无人值守的一把：有改动先 `git add -A` + commit
（pre-commit hook 跑 audit，被拦即中止）→ `push.ps1`（fetch / 落后 rebase / 重试，网络加固都在它里面，
别为定时任务另写一份）→ `link.ps1` → 复核 `HEAD == origin/<分支>` 且工作区干净。
退出码 0/1，日志落 `store/cache/logs/auto-sync-<时间戳>.log`（不进 Git）。

⚠️ 自动提交会把仓库里**所有未忽略的改动**并进一笔 —— 想分开提交的先自己提交；
遇到 rebase/merge 未完成状态会直接停下等人工。各机用哪种调度器、周几触发是机器事实，
记在 `store/machine/<主机名>/`，本文件不写。

`scripts/dotfiles-sync.ps1` 是同一套思路用在 Personal_Dotfiles（默认 `~/.dotfiles`，`-Repo` 可换路径）：
只提交**已跟踪**文件的改动（该仓库 README 禁用 `git add -A`，未跟踪文件只报告不入库）→
`push.ps1 -Repo <路径>` → 刷 OneDrive 明文包（`win\install.ps1 -Export`；包里有多余文件时跳过导出并报警，
避免误删）→ 复核。`push.ps1` 的 `-Repo` 参数就是为此加的，网络加固只有一份。

脚本自身跟着仓库走：新机器 clone 完直接 `pwsh scripts/auto-sync.ps1` 就能跑（hook 缺失会自动装）；
`dotfiles-sync.ps1` 还要求本机有 `~/.dotfiles` 克隆。**Qoder 自动化任务、日志、SSH 密钥都不在仓库里**，
新机器要重新建任务。

## registry.json 只记跨机器一样的事

`registry.json` 是**共享文件**，只放所有机器上相同的事实：
`repo` / `path` / `branch` / `license` / `source` / `note` / `mount` / `retired`。

**「这台机器拉没拉、拉到哪个 commit」是机器专属事实**，记在 `store/cache/_state.json`
（整个 `store/cache/` 被 .gitignore 排除，天然不进版本库，各机独立）：

- 判断本机有没有某个上游 skill：**看 `store/cache/<id>/` 在不在**，别看 registry
- 拉取后 `pull.ps1` 只写本机 state，**不碰 registry.json** —— 共享文件被各机回写会互相覆盖、
  产生无意义 diff，两台机器各拉一次就是 rebase 冲突
- 曾经有 `cached` / `commit` / `pulled_date` 三个字段混在 registry 里，记的是**登记那台机器**
  的状态：本机没实体它照写 `cached: true`，看的人会被骗；各机回写还会互相覆盖。已移除

## ⚠️ pre-commit hook 不会自己跟过来

**`.git/hooks/` 是 git 内部目录，任何仓库都不进版本库**（`git ls-files .git` 永远为空）。
所以「提交前跑 audit」这件事没法靠 clone 带过来：新机器 clone 完**默认没有 hook**，
`audit.ps1` 一次都不会被触发 —— 违规内容一路绿灯推上去，直到某台装了 hook 的机器才炸。
而且这个缺口是**静默**的：不报错、不提醒，看不出来。

- 新机器 clone 后跑一次 `install-hook.ps1`；之后 `sync.ps1` 每次同步会自动兜底校验并装配
- hook 内容**不含任何绝对路径**，靠 `git rev-parse --show-toplevel` 现算仓库根 ——
  换机器、换用户名都不用改（早期手写版写死了 `C:/Users/xxx/.skills/...`，是会坏的）
- **`scripts/audit.ps1` 是唯一权威检查器，别在别处复刻第二份**（Python 版、bash 版都不要）。
  复刻版不在版本库里就同步不出去，各机口径一不一致没人知道，结果就是
  「A 机当良性告警放行、B 机 exit 1 硬拦」。要加检查项或放宽口径，改 `audit.ps1` 本身
- **被拦住时去修 skill，不是加 `--no-verify`**：违规内容会卡住本机后续每一次提交，
  绕过只是把债务推给下一台机器

### 提交前：清掉 Python 测试留下的 `__pycache__`

`audit.ps1` 的「垃圾文件」检查是**扫文件系统，不看 git 状态** —— 就算 `.gitignore` 已经把
`__pycache__/` 和 `*.pyc` 排除、根本进不了版本库，它也照样报警并让 pre-commit hook 硬拦。
所以仓库里带 Python 脚本的 skill，跑过测试或 import 之后、`sync.ps1` 或 `git commit` 之前先清：

```bash
find store -type d -name __pycache__ -prune -exec rm -rf {} +
```

pyc 是字节码缓存（文件名带 `cpython-313` 这类版本标记），换 Python 版本即失效，
Python 下次 import 会自己重建，删掉不影响功能；留着才会带本机绝对路径进包、产生无意义 diff。
**历史上已踩过一次**：`local-bilibili-transcribe` 的 pyc 混进了 init 提交，
`.gitignore` 那两条规则就是为此加的，别再犯。

## ⚠️ 清理目录前：别信目录的 mtime

**往一个老目录里写一个文件，它的 mtime 就变成今天了。** 所以「目录显示今天建的」不能作为
「这是本次产物」的证据。实锤过一次：`~/.zcode` 的 mtime 是当天（因为被写了 `AGENTS.md`），
但里面 `cli/` 是 9/4 的 73MB 真实会话数据，差点被当残留清掉。

判断要看**目录里面**的内容和日期，不是目录本身的 mtime。
删除前先列出目标清单和依据，逐项确认 —— 尤其 `~/.zcode`、`~/.config` 这类可能混着真实数据的目录。

## 新增一个本地 skill

1. 在 `store/local/` 建目录 `local-<slug>/`
2. 写 `SKILL.md`，frontmatter 必须含 `name`（与目录名逐字符一致）、`description`、`version: v0.1`
3. 在 `routing.json` 的 `groups` 里**归组**（决定哪些 agent 会挂它）；忘了归组 → 回退 `defaults.clients`（全挂）并在 link 报告里被点名
4. 跑 `link.ps1` —— 按各 agent 画像挂载

## 用 skill-creator 创建 skill 时

本机用的是派生版 `local-skill-creator-anthropics-skills`（远程原版已停止挂载）。它开头**内置了本机适配说明** —— 落盘位置、命名正则、version 字段、workspace 该放哪、不打包 .skill，照它走就行，这里不重复。

## 内容要分清"跨 agent 通用"还是"某个 agent 专属"

技能不再全量挂给每个 agent：每个技能归入 `routing.json` 的某个 `groups` 组，每个 agent 有自己的**画像**（`clients.<name>.groups`），只挂画像所含组里的技能。写之前先问一句：
**这段内容，换成另一个 agent 来读还有用吗？**

> 别在文档里写死各 agent 画像 —— 新 agent 接入或调整画像后会变，看 `routing.json` 才是准的。

- **通用**（路径格式、junction 用法、目录位置）→ 归 `core` 组，每个 agent 都挂
- **按用途分**（技能开发 / 硬件EDA / 文件整理 / 视频转录 / 桌面知识库 / 云端接入）→ 归对应功能组，由各 agent 画像决定要不要
- **只对某个 agent 成立** → 归它专属的组（如 `wb-only`），或在 `skills` 段做单点覆盖：

```json
"groups": {
  "wb-only": { "skills": ["local-workbuddy-quirks"], "why": "内容全是 WorkBuddy 宿主特有的，别的 agent 读它纯属噪音" }
}
```

**挂载决策优先级**（从高到低）：`skills` 段单点例外 > `clients.<name>.exclude_skills` > `groups` 分组 > `defaults.clients` 兜底（未归组的技能）。**machine 档不归组**，按主机名匹配后挂给所有 client（但被 `exclude_skills` 点名时照样排掉）。

`link.ps1` 按画像挂载：画像不含该技能所在组就**不挂**，已经挂过的会顺手摘掉（输出里显示 `UNMOUNT`）。

### 组要、但组里个别技能是噪音 → `exclude_skills`

画像只能**整组**取舍，碰上「这组大半有用、个别没用」就尴尬 —— 例如 opencode 只做编程：`core` 里的
仓库维护规则 / 资产地图 / Windows 路径约定对它全是噪音，但 `core` 里的「先写计划、先写脚本」它又要。两种解法：

- ❌ 在 `skills` 段给每个要排的技能写 client **白名单** —— 得把其余 5 个 agent 全列一遍，将来新增 agent 必漏
- ✅ `clients.<name>.exclude_skills: ["某技能", ...]` —— 一处声明，只影响这一个 agent

```json
"opencode": { "groups": ["core", "eda"],
  "exclude_skills": ["local-skills-hub", "local-jlceda-design-review", "wgc-work1-px", "..."] }
```

**判据**：这个 agent 的职责是什么？只留**它真要干活时用得上**的，别为了「反正不占地方」全挂 ——
每个技能都占上下文，噪音会稀释它对本职工作的注意力。

### 画像的两种写法，以及"临时全挂"

- **正列** `["core","eda"]` —— 只挂这两组。
- **否定** `["*","!file-ops","!media"]` —— 全部组但排除这两组。
  主 agent 用否定写法（WorkBuddy = `["*","!file-ops","!media","!desktop-kb","!cloud"]`）的理由：
  新增或未归组的技能会**自动先挂到它身上**跑探索，稳定后再归组分配给别的 agent。
- **运行期临时全挂**（不写盘、用完即还原）—— 这里的"运行期"指**这一次 `link.ps1` 执行**，跟对话无关；用于主 agent 临时要全套技能的场景：

```powershell
pwsh .\link.ps1 -OverrideGroups "workbuddy=*"       # 临时把 workbuddy 挂成全部技能
pwsh .\link.ps1 -OverrideGroups "zcode=core,eda"    # 也能临时收窄/换一组
pwsh .\link.ps1                                      # 再跑一次普通 link = 还原
```

    支持 `!` 否定（`"workbuddy=*,!media"`）；报告里会打 `⚠️ 运行期覆盖` 那行提醒 —— 它不是持久设置。

**⚠️ 无论哪种改法，都要新开会话才生效。** agent 是在**会话启动时**扫描技能目录生成列表、并快照进 system prompt 的
（WorkBuddy 的缓存落在 `~/.workbuddy/.skill-list-cache.json`），**对话中途改文件系统它不会重扫**。
两种改法的差别只在**会不会自动回退**：

- 改 `routing.json` 或改 skill 内容 → 持久，新会话生效后一直有效
- `-OverrideGroups` 运行期覆盖 → 不写盘，同样要新会话才生效，但下次任意一次普通 `link.ps1` 自动还原

**反例（真踩过，两次同源）**：`local-wgc-machine`（已拆解）犯过两次同类错误 ——

1. **按 agent 混装**：里面塞了一半 WorkBuddy 宿主特有的东西（工具层输出拿不到、安全策略、沙箱代理），
   而它挂给了所有已安装 agent —— ZCode / opencode / Qoder 读到的全是"WorkBuddy 的毛病"，纯噪音甚至误导。
   后来拆出 `local-workbuddy-quirks`（只挂 WorkBuddy）才算干净。
2. **按机器混装**：它同时标着「本机 WGC_MACHINE」又住在跟随 Git 的 `store/local/` 里，
   于是公司电脑上读到的机型、磁盘、git 路径、网络结论**全是家那台的** —— 其中「github.com:443 超时」
   与实情（通）完全相反，会让人无谓地折腾 SSH 绕行和代理。
   后来按「通用 / 机器专属」两层拆开：`local-windows-shell-conventions` + `store/machine/<主机名>/`。

**教训**：写一个 skill 前先问「这个事实**换台机器 / 换个 agent** 还成立吗」。
只对某台机器成立的 → `store/machine/<主机名>/`（不会被挂到别的机器）；
只对某个 agent 成立的 → `routing.json` 的 `groups` 分组 + 该 agent 画像（或 `skills` 段单点覆盖）。

## description 长度规范

description 是唯一常驻上下文的字段，所有 skill 共享这笔预算（QClaw 那边 `maxSkillsPromptChars` 总和上限 20000，可在 `openclaw.json` 里调）。

- **目标 300~500 字符**
- 超 500 要有理由（如 agent-reach 要列举 16 个平台的触发词，955 字符）
- **硬上限 1024**（opencode 官方文档要求；实测它的实现里没有强制校验，但别的客户端可能截断，别越线）

写触发词，但别把同一个意思堆三遍。

## 什么时候该把上游 skill 派生成本地 fork

判据是**差异的性质**，不是大小：

1. **功能性差异** —— 它某一步在本机根本跑不通，必须换实现（不是"建议不合口味"）
2. **持续冲突** —— 上游更新频繁，且总撞在我们改动的位置
3. **上游停更** —— 没人维护，改动不会再有合并问题
4. **强制绑定需求** —— 需要它**无条件**遵守本地约束，而 skill 之间没有依赖机制、靠 description 触发只是概率事件（见下）

只是流程约定不合（比如"它不管 version""它建议写长描述"）**不值得 fork** —— 代价是从此背上游同步债，还会让溯源变脏。

正确的替代做法：写一个**我们自己的新 skill** 补那个洞，各司其职。

## ⚠️ skill 之间没有"必须读"的机制

这一点必须知道：**A skill 不能要求 B skill 先被加载**。`available_skills` 只给模型看 name + description，要不要真的去读某个 skill 由模型自己判断 —— 是概率，不是保证。

也就是说，用户直接调 `/skill-creator` 时，模型**不一定会**去读本 skill。补救只能靠这三层：

| 层次 | 手段 | 可靠性 |
|---|---|---|
| 1 | 在**被调用的那个 skill** 里加一行指针（= 对它做极小派生） | 100%（只要执行它就一定读到） |
| 2 | 强化本 skill 的 description，把触发场景写全 | 提高概率 |
| 3 | 写进 agent 的用户级指引文件（ZCode: `~/.zcode/AGENTS.md`、opencode: `~/.config/opencode/AGENTS.md`） | 100%，但仅对该 agent，且 WorkBuddy 没有全局通道（只读项目目录的 CODEBUDDY.md/AGENTS.md） |

- 它的"自动优化 description"依赖 `claude` CLI，**本机没有**，跑不了，靠人工判断。

命名必须匹配 `^[a-z0-9]+(-[a-z0-9]+)*$`（小写字母数字 + 单连字符），**禁止** `@` `.` 大写字母 下划线 连续连字符。opencode 会强制校验，不符合就静默加载失败。

派生自 GitHub 的用 `local-<slug>-<reposlug>` 放 `store/fork/`，并在 `.upstream` 记录 `upstream_repo/path/base_commit/reason`（reason ≤3 行）。

## 实例：让 qoder 自动跑「skills 更新」

**原理**：description 触发只是概率（见上节表格第 2 行）；要某个 agent **100% 自动**响应，只能写它的**用户级指引文件**（第 3 行）。qoder 的这个文件官方确认是 **`~/.qoder/AGENTS.md`**（静态记忆、用户级、跨项目；CN 版在 `~/.qoder-cn/AGENTS.md`；出处 `docs.qoder.com/zh/cli/memory`）。

**双保险**：qoder 挂着 `core` 组即含本 skill（以 `routing.json` 为准），description 触发词已强化 —— AGENTS.md 落地后，用户一说「skills 更新」就走固定流程，不依赖模型是否恰好加载了本 skill。

**落地方法**：哪台机器装了 qoder，就把下面全文复制到那台的 `~/.qoder/AGENTS.md`（**没装的机器别建空目录**）。全文自包含，qoder 会话启动时注入：

```markdown
# Skills 仓库自动更新（~/.skills）

用户说「skills 更新」「更新 skills」「同步技能库」「技能更新」「拉一下 skills」
「sync skills」等表达"同步 skills 仓库"意图时，直接按下面流程执行，不要再问：

1. 读 ~/.skills/store/local/local-skills-hub/SKILL.md —— 完整规则以它为准
2. git -C ~/.skills status --short 看本机有没有未提交改动：
   - 有 → pwsh ~/.skills/scripts/sync.ps1 -Commit "<本次改动说明>"
     （提交 + pull --rebase + push + hook 兜底校验 + link 刷新挂载，一把完）
   - 没有 → pwsh ~/.skills/scripts/sync.ps1（拉远端 + hook 校验 + link）
3. pwsh ~/.skills/scripts/audit.ps1 合规复核。被拦住就修 skill，
   禁止 --no-verify；audit.ps1 是唯一权威检查器，别用 Python/bash 复刻
4. push 失败 → 两条网络路线互换重试（沙箱代理 http://127.0.0.1:58185 ↔ 直连），
   别断定"网络不通"；api.github.com 始终通，查远端 SHA 用它
5. 收尾复核：git -C ~/.skills log --oneline -1 与远端 master 的 SHA 一致

铁律：
- 机器事实以 ~/.skills/store/machine/<主机名>/SKILL.md 为准，别套用别台机器的结论
- 改 v0.x skill 可直接改并回报；v1.0+ 必须先经用户确认
- store/cache/ 不进 Git；本机拉取状态在 store/cache/_state.json
- 脚本是 PowerShell 7（pwsh）；输出中文在某些终端显示乱码是代码页问题，不影响判定
```

> 家那台（`wgc-machine`）已装 qoder 国际版 —— 上述提示词在家那台落地即可，本机没装不建目录。

## skill 没生效怎么查

**先排除最常见的一种**：改了挂载或 skill 内容，却还留在**同一个对话**里 —— 必须新开会话（见"画像的两种写法"一节）。

1. 是不是 junction 没刷新 → 跑 `link.ps1`
2. 目录名与 frontmatter `name` 是否逐字符一致
3. 命名是否符合上面的正则
4. 是否被改名为 `SKILL.md.disabled`
5. 该 agent 是否认这个目录（见 `local-windows-shell-conventions` 的挂载表）
