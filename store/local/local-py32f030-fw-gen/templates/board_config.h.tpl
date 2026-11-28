#ifndef __BOARD_CONFIG_H
#define __BOARD_CONFIG_H

/* ============================================================
 * 板级引脚唯一来源
 * 规则：引脚号只在本文件定义；driver/device 不得出现字面量引脚号。
 * 端口/引脚宏成对出现；AF 宏只在复用脚定义。
 * 极性注释必须写清"高/低分别对应负载开/关"，别只写信号名。
 * ============================================================ */

#include "py32f0xx_ll_gpio.h"

/* --- 输出脚（初值按负载有效电平定，不一律填 0）--- */
/* 例：屏电源 P-MOS 高边，栅极 10k 上拉 ⇒ 低=开屏，高=关屏；上电先关屏 */
#define TFT_EN_PORT      GPIOB
#define TFT_EN_PIN       LL_GPIO_PIN_3

/* 例：灯地 N-MOS，高=通电，低=断电 */
#define RGB_EN_PORT      GPIOB
#define RGB_EN_PIN       LL_GPIO_PIN_2

/* 例：加热 TIM14_CH1(AF0) → R18 → 低边 N-MOS 栅极 ⇒ 高=加热开，低=关断 */
#define HEAT_PWM_PORT    GPIOB
#define HEAT_PWM_PIN     LL_GPIO_PIN_1
#define HEAT_PWM_AF      LL_GPIO_AF0_TIM14

/* --- 输入脚 --- */
/* 例：咪头吸烟检测，1=吸烟中，无上下拉（偏置由模块提供），EXTI0 上升沿 */
#define KEY_MI_PORT      GPIOF
#define KEY_MI_PIN       LL_GPIO_PIN_0

/* 例：电源键，0=按下，内部上拉，EXTI3 下降沿 */
#define PIN_KEY_PORT     GPIOF
#define PIN_KEY_PIN      LL_GPIO_PIN_3

/* 例：烟弹检测分压，禁止上下拉，EXTI7 上升沿；测阻时切模拟并关 EXTI7 */
#define HEAT_TEST_PORT   GPIOA
#define HEAT_TEST_PIN    LL_GPIO_PIN_7

/* --- AF 脚 --- */
/* 例：WS2812 TIM3_CH1(AF1) */
#define LED_DIN_PORT     GPIOA
#define LED_DIN_PIN      LL_GPIO_PIN_6
#define LED_DIN_AF       LL_GPIO_AF1_TIM3

/* 例：USART1，网名 RXD 是对端视角——PA2 是本机 TX */
#define UART_TX_PORT     GPIOA
#define UART_TX_PIN      LL_GPIO_PIN_2
#define UART_TX_AF       LL_GPIO_AF1_USART1

#define UART_RX_PORT     GPIOA
#define UART_RX_PIN      LL_GPIO_PIN_10
#define UART_RX_AF       LL_GPIO_AF1_USART1

/* --- 保持复位默认，禁止重配 --- */
/* PA13=SWDIO / PA14=SWCLK / PF2=NRST —— 不出现在配置表里 */

/* --- 事件标志宏（interrupt.c 用）--- */
#define EVT_MIC_TRIGGER      evt_mic_trigger
#define EVT_KEY_PRESSED      evt_key_pressed
#define EVT_CHG_INSERT       evt_chg_insert
#define EVT_POD_INSERT       evt_pod_insert

#endif /* __BOARD_CONFIG_H */
