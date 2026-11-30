---
name: local-embed-fsm
description: 嵌入式状态机设计：状态模型与事件、迁移闸门（多前置条件逐个显式校验）、逆向迁移与单向锁存、超时与重试上限、ACK/NACK 与 pending 标志、模式切换的瞬态容差、非法事件策略，附三种实现范式（每状态 handler + 统一错误闸门／函数指针表派发／带重试上限的 ACK 超时）与反模式清单（隐式 flag 当状态、idle 触发超时、无出口 retry、恢复路径复制 init）。触发：状态机、FSM、状态迁移、卡在某个状态、卡在 downloading、重试、超时、ACK/NACK、pending 标志、事件驱动。不适用：RTOS 调度问题（除非状态机本身就是主要抽象）。
version: v0.1
---

> 成熟度 v0.1（完善中）—— 可直接改，改完回报改了什么。
> 来源：fork 自 `AmethystLuna/embedded-workbench` 的 `state-machine-design`，见 `.upstream`。已删除指向不存在的 `dsh-model-everything` 插件的引用。
> 只放稳定方法，不写日期与 changelog。

# State Machine Design

## Core Rules

- **Fix the state model, not the symptom.** Every in-progress or pending flag must have explicit success, failure, timeout, and reset exits.
- Timeout logic must be gated on real pending work. **Idle states must not trigger retry, recovery, or error transitions.**
- Do not trust a low-level send return value as proof of delivery when an application-layer ACK exists. Use the protocol's completion signal.
- When adding retries, also define attempt timestamps, backoff rules, and cleanup paths so the machine cannot lock up silently.
- If pause, stop, or reconnect can interrupt the normal flow, add an explicit recovery or re-drive branch instead of assuming the old path will naturally resume.

## Transition Gates

- When a transition depends on multiple preconditions, verify **every one** explicitly at the gate. Do not rely on implicit assumptions ("the timer expired, therefore everything must be healthy"). A single unchecked precondition is the most common source of silent state corruption.
- If a target state's preconditions can become false while already in that state, define a **reverse transition** back to the source state. One-way latches without fallback paths will eventually leak incorrect state to downstream consumers.

## Transient Tolerance

Distinguish genuine state-changing events from transient perturbations during mode switches, direction reversals, or re-initialisation windows. The latter need a tolerance or grace window; only the former should advance the state machine or increment error counters.

## Implementation Patterns

### Pattern A — Per-State Handlers + Unified Error Gate

Each state gets its own handler. The dispatcher is a pure `switch(state)`. A unified fault-threshold check runs **after all** handlers — no handler triggers the error transition itself. Handlers stay simple, fault logic is centralised.

```c
typedef enum {
    COMM_STATE_INIT,
    COMM_STATE_IDLE,
    COMM_STATE_SAMPLE_STARTING,
    COMM_STATE_SAMPLING,
    COMM_STATE_ERROR,
    COMM_STATE_RECOVERING,
} comm_state_t;

typedef struct {
    comm_state_t state;
    uint32_t     command_fail_count;
    uint32_t     warmup_start_time;
    bool         data_ready;
    bool         communication_lost;
} comm_runtime_t;

static void comm_handle_idle(comm_runtime_t *rt) {
    rt->warmup_start_time = sys_tick();
    comm_start_sample();
    rt->state = COMM_STATE_SAMPLE_STARTING;
}

static void comm_handle_initializing(comm_runtime_t *rt) { /* ... */ }

static void comm_handle_error(comm_runtime_t *rt) {
    static uint32_t retry_tick = 0;
    if (retry_tick == 0) {
        retry_tick = sys_tick();
        rt->data_ready = false;
    }
    comm_power_off();
    if (sys_tick() - retry_tick < 500) return;   // 500 ms cooldown
    retry_tick = 0;
    rt->state = COMM_STATE_RECOVERING;
}

static void comm_handle_recovering(comm_runtime_t *rt) {
    comm_handle_initializing(rt);   // recovery REUSES init — no duplicated paths
}

static void comm_state_process(comm_runtime_t *rt) {
    switch (rt->state) {
    case COMM_STATE_INIT:            comm_handle_initializing(rt);    break;
    case COMM_STATE_IDLE:            comm_handle_idle(rt);            break;
    case COMM_STATE_SAMPLE_STARTING: comm_handle_sample_starting(rt); break;
    case COMM_STATE_SAMPLING:        comm_handle_sampling(rt);        break;
    case COMM_STATE_ERROR:           comm_handle_error(rt);           break;
    case COMM_STATE_RECOVERING:      comm_handle_recovering(rt);      break;
    default:
        rt->state = COMM_STATE_INIT;   // unknown state → safe fallback
        break;
    }

    // Unified error gate: after every state, so a new state cannot bypass it.
    if (rt->command_fail_count >= COMM_MAX_FAILS) {
        rt->state = COMM_STATE_ERROR;
        rt->command_fail_count = 0;
        rt->communication_lost = true;
    }
}
```

Key properties:

- **Fault logic is centralised** — the gate runs exactly once, after every state.
- **Recovery reuses init** — no duplicated paths to drift apart.
- **All exits are explicit** — Error has a cooldown, then transitions to Recovering.
- **Unknown state → safe fallback** — `default` resets to Init.

### Pattern B — Function-Pointer Table Dispatch

Heavier than `switch`, useful when states are added or removed frequently, or handlers need different signatures.

```c
static const struct {
    comm_state_t state;
    void (*process)(void);
} comm_state_table[] = {
    { COMM_STATE_INIT,       comm_init_process       },
    { COMM_STATE_IDLE,       comm_idle_process       },
    { COMM_STATE_CONNECTED,  comm_connected_process  },
    { COMM_STATE_ERROR,      comm_error_process      },
    { COMM_STATE_RECOVERING, comm_recovering_process },
};

void comm_state_dispatch(void) {
    for (size_t i = 0; i < ARRAY_LEN(comm_state_table); i++) {
        if (g_comm_runtime.state == comm_state_table[i].state
            && comm_state_table[i].process != NULL) {
            comm_state_table[i].process();
            return;
        }
    }
    g_comm_runtime.state = COMM_STATE_INIT;   // unknown state → safe default
}
```

### Pattern C — ACK Timeout With Explicit Retry Limit

All core rules in one function: timeout gated on pending work, explicit retry count, predefined maximum, all exits defined.

```c
static void comm_ack_check(uint32_t now_sec) {
    if (!g_comm.report_in_progress) return;                          // no work pending
    if (elapsed_sec(g_comm.send_time, now_sec) < COMM_ACK_TIMEOUT_S) return;

    if (g_comm.retry_count == 0) {
        g_comm.retry_count++;
        g_comm.send_time = now_sec;
        comm_send_report();                                          // one automatic retry
        return;
    }
    g_comm.report_in_progress = false;                               // retries exhausted
    g_comm.retry_count = 0;
    comm_report_result(false);
}
```

## Anti-Patterns

```c
// BAD: implicit state via flags — every new flag creates untested combinations
if (g_flags.busy && !g_flags.paused && g_flags.online) { ... }
// Fix: explicit enum — exactly one valid state at all times

// BAD: idle state triggers timeout — retry fires with nothing pending
if (elapsed_ms(t0, now) > TIMEOUT) { retry(); }   // t0 always running

// BAD: retry loop with no exit condition
void retry_forever(void) {
    while (!send_packet()) { delay(100); }        // locks up if the link is dead
}

// BAD: recovery path duplicates init logic instead of reusing it
// — the copy drifts; one path gets a fix, the other doesn't

// BAD: error handler power-cycles with no cooldown
// — faster than the hardware spec allows, producing unpredictable state
```

## When To Escalate

- Diagnostics pointing at an architecture-level or state-machine design defect deserve high-level remediation (boundary clarity, lifecycle contracts, reversible transitions), not ad-hoc runtime patches.
- 运行期资源（任务栈、ISR 边界、存储、异步标志）的问题 → `local-embed-firmware`。
- 状态机里的寄存器/内存/链接段问题 → `local-embed-driver`。
- 卡死后进了 HardFault 或看门狗复位 → `local-embed-firmware/references/hardfault.md`。
